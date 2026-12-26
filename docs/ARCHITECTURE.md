# Architecture overview

MalaysiaCrime is a Django 5.2 website running on Python 3.13. This page describes the `modernise` branch. The legacy version (Django 1.3.1, Python 2.7) is on `master`.

People mark a crime on a map, and other people can comment on it. Anyone can also subscribe to an area of the map and get email alerts about new reports there.

The code has four Django apps: `crime`, `main`, `feeds` and `monitor`. All four depend on one shared model, `Crime`, in [`crime/models.py`](../crime/models.py).

## Diagram

```mermaid
graph TD
    subgraph L1[" "]
        h1["1. WHO STARTS IT<br/>a person or<br/>a timer"]
        browser["Web browser<br/>(a visitor)"]
        cron["cron timer<br/>(once a day)"]
    end

    maps["Leaflet + MapTiler<br/>(map library and tiles)"]

    subgraph L2[" "]
        h2["2. URL ROUTER<br/>reads the address,<br/>picks an app"]
        urls["urls.py"]
    end

    subgraph L3[" "]
        h3["3. APPS<br/>Python code that<br/>builds each page"]
        comments["comments<br/>(add-on package)"]
        main["main<br/>home page, lists"]
        feeds["feeds<br/>GeoRSS feeds"]
        crime["crime<br/>report, show, edit"]
        monitor["monitor<br/>subscribe to an area"]
        sendall["monitor: send_all<br/>(command)"]
    end

    subgraph L4[" "]
        h4["4. MODELS<br/>the kinds of data;<br/>each one is a table"]
        commentModel["Comment<br/>a comment on a report"]
        crimeModel["Crime<br/>one crime report"]
        monitonModel["Moniton<br/>an email + map area"]
    end

    email["Email server"]

    subgraph L5[" "]
        h5["5. DATABASE<br/>the file that<br/>stores all data"]
        db[("modernise.db")]
    end

    h1 ~~~ h2 ~~~ h3 ~~~ h4 ~~~ h5

    browser -.->|map script| maps
    browser -->|request| urls
    cron --> sendall

    urls -->|"/comments/"| comments
    urls -->|"/"| main
    urls -->|"/feeds/"| feeds
    urls -->|"/crime/"| crime
    urls -->|"/monitor/"| monitor

    comments --> commentModel
    main --> commentModel
    feeds --> commentModel
    crime --> commentModel
    main --> crimeModel
    feeds --> crimeModel
    crime --> crimeModel
    sendall --> crimeModel
    monitor --> monitonModel
    sendall --> monitonModel
    sendall -.->|alert emails| email

    commentModel --> db
    crimeModel --> db
    monitonModel --> db

    classDef head fill:none,stroke:none,color:#000,font-weight:bold
    classDef user fill:#e3f2fd,stroke:#1e88e5,color:#000
    classDef route fill:#ede7f6,stroke:#5e35b1,color:#000
    classDef app fill:#e8f5e9,stroke:#43a047,color:#000
    classDef model fill:#fff8e1,stroke:#f9a825,color:#000
    classDef store fill:#eceff1,stroke:#546e7a,color:#000
    classDef ext fill:#ffebee,stroke:#c62828,color:#000,stroke-dasharray:5 5

    class h1,h2,h3,h4,h5 head
    class browser,cron user
    class urls route
    class crime,main,feeds,comments,monitor,sendall app
    class crimeModel,commentModel,monitonModel model
    class db store
    class maps,email ext
```

The diagram has five layers, and you read it from the top. A visitor's browser starts most actions, and a cron timer on the server starts the daily email job. Next is `urls.py`, which looks at the start of the address (like `/crime/`) and picks an app. An app is a folder of Python code for one part of the site, and its views (Python functions) build the pages. `send_all` is in the `monitor` app too, but you run it from the command line instead of a web page.

Under the apps are the models. Each model is one kind of data, and Django saves it as a table: `Crime` is a crime report, `Comment` is a comment on one, and `Moniton` is an email address with a map area. Most of the arrows end at `Crime`, since almost every app reads crime reports. At the bottom, all the tables live in one SQLite file, `modernise.db`.

The red dashed boxes are services outside our project. The browser downloads the Leaflet map library from unpkg.com and the map pictures (tiles) from MapTiler, so the map only works when you're online and `MAPTILER_API_KEY` is set. The email server is only used if you configure one. By default the emails are printed in the server log.

The diagram is also saved as [`images/architecture.png`](images/architecture.png) and [`images/architecture.svg`](images/architecture.svg). To change it, edit [`images/architecture.mmd`](images/architecture.mmd) and render it again. If you'd rather move the boxes by hand, open [`images/architecture.excalidraw`](images/architecture.excalidraw) on [excalidraw.com](https://excalidraw.com) (File, then Open). That file has the same boxes, arrows and layer names, just without the grey background behind each layer.

## How a request moves through the code

1. The browser asks for a URL, for example `/crime/create/`.
2. [`urls.py`](../urls.py) in the project root looks at the first part of the path and sends the request to one app:

   | Path starts with | Goes to | URL file |
   | --- | --- | --- |
   | `/` | `main` | [`main/urls.py`](../main/urls.py) |
   | `/crime/` | `crime` | [`crime/urls.py`](../crime/urls.py) |
   | `/monitor/` | `monitor` | [`monitor/urls.py`](../monitor/urls.py) |
   | `/feeds/` | `feeds` | [`feeds/urls.py`](../feeds/urls.py) |
   | `/comments/` | the `django-contrib-comments` package | (inside the package) |
   | `/admin/` | Django's built-in admin site | (inside Django) |
   | `/static/` | CSS and images in [`static/`](../static) | only when `DEBUG = True` |

3. The view function in that app reads or writes the database through a model, then fills in an HTML template from [`templates/`](../templates).
4. Every page loads Leaflet 1.9.4 in [`templates/base.html`](../templates/base.html), and each page's own template uses it to draw its map. Leaflet replaced Google Maps API v2, which is shut down. The report forms can also look up an address with MapTiler ([`templates/maps/address_search.html`](../templates/maps/address_search.html)).

## The four apps

### `crime`: crime reports

This is the main app. All four apps use its `Crime` model, and it has the pages to create, show and edit a report.

- [`models.py`](../crime/models.py) has the `Crime` model. Each report has a headline, date, location text, map position (`lat`, `lng`, `zoom`), an icon type, details, the author's name, the IP address of whoever posted it, an edit password and an `is_removed` flag. `save()` makes the URL slug from the headline. The same file has `recently_commented()`, which finds the reports with the newest comments. Both `main` and `feeds` use it. WP7 moved it here so the query is only written once.
- [`passwords.py`](../crime/passwords.py) turns the edit password into a hash (PBKDF2 with SHA-256, 600,000 rounds) before it's saved, and checks the password when someone edits a report. WP5 added it, so passwords aren't saved as plain text anymore.
- [`views.py`](../crime/views.py) has `create`, `update`, `show` (redirects from an id to the slug URL) and `title` (shows a report by its slug).
- The report page, [`templates/crime/show.html`](../templates/crime/show.html), also lists the comments on that report using Django's comments app. Below them is the form for posting a new comment, which sends to `/comments/post/`. The original author turned the form off in October 2011 (commit `375ff40`), and we turned it back on. After posting, `comments/posted.html` links back to the report and to the Commented page, and the report moves to the top of `/recent/commented/`.
- [`forms.py`](../crime/forms.py) has `CrimeCreateForm` and `CrimeUpdateForm`. To edit a report, all you need is the password that was set when the report was made.
- [`migrations/`](../crime/migrations) has the Django migrations. `0001` creates the table. The South migrations from the legacy app are only on `master`.
- [`management/commands/import_legacy_data.py`](../crime/management/commands/import_legacy_data.py) copies reports, subscriptions and comments from a legacy database into a new one. See the [README](../README.md#import-a-legacy-sqlite-snapshot).
- [`admin.py`](../crime/admin.py) shows the reports in the Django admin site.

URLs: `/crime/create/`, `/crime/update/<id>/`, `/crime/show/<id>/`, `/crime/title/<slug>/`.

### `main`: home page and lists

`main` has no model of its own. It reads `Crime` and Django's `Comment` model.

- [`views.py`](../main/views.py) has four views:
  - `index` is the home page. It shows the newest reports, 20 per page, in a list and on the map. `/?page=2` shows the next 20, and a page number that doesn't exist gives a 404 error. WP7 added the pages. Before that, the home page loaded up to 500 reports at once.
  - `recent_updated` shows the 200 reports that were changed most recently.
  - `recent_commented` shows the reports with the newest comments, using `recently_commented()` from `crime/models.py`.
  - `search` finds reports by headline, location, details or author, 20 per page. It replaced the Google search box.
- [`urls.py`](../main/urls.py) also serves the `/about/` page, plus `icons.js`, `robots.txt` and `sitemap.xml`.

URLs: `/`, `/recent/updated/`, `/recent/commented/`, `/about/`, `/search/`, `/sitemap.xml`.

### `feeds`: RSS feeds with map positions

`feeds` makes GeoRSS feeds, which are RSS feeds where each item also has a point on the map.

- [`feeders.py`](../feeds/feeders.py) has three feed classes:
  - `LatestEntries`: the 50 newest reports.
  - `UpdatedEntries`: the 10 reports that were changed most recently.
  - `CommentedEntries`: the reports from the 10 newest comments, using the same `recently_commented()` function as `main`.

URLs: `/feeds/latest.xml`, `/feeds/updated.xml`, `/feeds/commented.xml`.

The three feed classes share a parent class, `CrimeFeed`. The titles and descriptions come from [`templates/feeds/`](../templates/feeds).

[`templatetags/markup.py`](../feeds/templatetags/markup.py) has the `markdown` filter. It turns the report text into HTML and removes unsafe parts, such as scripts. The report page and the comment pages use it too.

See [`m5-feeds.md`](m5-feeds.md) for how we moved this app to Django 5.2.

### `monitor`: email alerts for an area

A visitor draws a box on the map and types an email address. Once a day, a script emails them the new reports inside that box.

- [`models.py`](../monitor/models.py) has the `Moniton` model (short for "monitoring unit"). It stores the email, the edges of the box (`top`, `right`, `bottom`, `left`), the map centre and zoom, and a unique `uuid` that goes into the unsubscribe and information links.
- [`views.py`](../monitor/views.py) has `subscribe`, `unsubscribe` and `information` (shows the area someone subscribed to).
- [`management/commands/send_all.py`](../monitor/management/commands/send_all.py) runs as `python manage.py send_all`. It finds the reports from the last 24 hours and emails each subscriber the ones inside their box. The original site ran it from a cron job (a timer on the server). Nothing in this repository or in our Docker setup runs it automatically.
- [`admin.py`](../monitor/admin.py) shows the subscriptions in the Django admin site.

URLs: `/monitor/subscribe/`, `/monitor/unsubscribe/<uuid>/`, `/monitor/info/<uuid>/`.

## Project-level files

| File or folder | What it does |
| --- | --- |
| [`settings_default.py`](../settings_default.py) | The settings that `manage.py` uses. They use SQLite (`modernise.db`), turn CSRF protection on, and read `SECRET_KEY`, `MAPTILER_API_KEY` and a few others from environment variables. If `SECRET_KEY` isn't set, the site stops with an error. |
| [`__init__.py`](../__init__.py) | Makes the project folder a Python package called `malaysiacrime`. It also has `SetRemoteAddrFromForwardedFor`, a middleware that copies the `X-Forwarded-For` header into `REMOTE_ADDR`. Since WP5 it only does this when the header is a valid IPv4 address. It still can't tell who sent the header, so on a real server only a trusted proxy should set it. |
| [`urls.py`](../urls.py) | The root URL router (see the table above). |
| [`manage.py`](../manage.py) | Django's command-line tool (`runserver`, `migrate`, `test`, `send_all`). |
| [`templates/`](../templates) | The HTML templates used when the site runs. `base.html` is the layout every page shares. |
| [`static/`](../static) | CSS in `stylesheets/` (based on Blueprint), images and map icons. |
| `crime/templates/`, `main/templates/`, `monitor/templates/` | A second, older copy of most templates. The tests use these (see below). |
| [`MAINTENANCE_CSRF_SECURITY.md`](../MAINTENANCE_CSRF_SECURITY.md), [`WP7_REPORT.md`](../WP7_REPORT.md) | Reports from WP5 and WP7 about what they changed and how they tested it. |

## How the apps connect

| App | Uses `Crime` | Uses `Comment` | Own model |
| --- | --- | --- | --- |
| `crime` | yes (owns it) | yes (the report page lists comments) | `Crime` |
| `main` | yes | yes | none |
| `feeds` | yes | yes | none |
| `monitor` | yes (`send_all.py`) | no | `Moniton` |

Every app reads `Crime`, so changing a field in [`crime/models.py`](../crime/models.py) can break all four apps. Before you change that model, go through every row in this table, and don't forget to run `makemigrations`.

## Things to know before you change code

These are the problems and limits we know about.

| Problem or limit | Where |
| --- | --- |
| A headline without Latin letters or numbers, for example only Chinese characters, gives an empty slug. The report is saved, and then the home page, search, two feeds and the sitemap give error 500. | `crime/models.py` |
| Two headlines with the same slug, such as "Car theft" and "Car theft!", give error 500. | `crime/models.py` |
| A removed report can still be edited with its password. | `crime/views.py` |
| Links in the emails open the old website, and `&` is shown as `&amp;` in the alerts. | `monitor/templates/monitor/` |
| GitHub Actions doesn't run the tests of the `main` app. | `.github/workflows/` |
| Reports are shown to everyone as soon as they are posted. Nobody checks them first. | `crime/views.py` |
| Area alerts are only sent when someone runs `send_all`. | `monitor/management/commands/send_all.py` |
| Emails are printed in the log until an email server is configured. | `settings_default.py` |
| Docker starts Django's development server with `DEBUG` on. A public site needs a production server, `DEBUG=false` and its own `ALLOWED_HOSTS`. | `Dockerfile`, `settings_default.py` |
| `X-Forwarded-For` can be faked unless a trusted proxy sets it. | `__init__.py` |

### Two copies of the templates

Most templates exist twice: once in the root [`templates/`](../templates) folder and once inside each app (for example `main/templates/main/index.html`). The two copies are different.

- When the site runs, Django looks in the root `templates/` folder first, so it uses the root copy.
- Some tests in [`crime/tests/`](../crime/tests) and [`monitor/tests.py`](../monitor/tests.py) set the template `DIRS` to empty, so Django uses the app copy.

So if you change a page, change the root copy, and if a test checks that page, see whether the app copy needs the same change.
