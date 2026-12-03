Snapshot: 3d58b3077520bdec4b0a13905119274adba012d1
Path: README.md

   1 | # MalaysiaCrime
   2 | 
   3 | <img src="static/images/logo.gif" alt="Malaysia Crime logo">
   4 | 
   5 | MalaysiaCrime is a website where people can report crimes on a map of Malaysia, comment on them, and get email alerts for an area they pick. It was built between 2009 and 2011 with Python 2.7 and Django 1.3.1.
   6 | 
   7 | Our group's repository, https://github.com/yy-y22/malaysiacrime, is a fork of [Sinar/malaysiacrime](https://github.com/Sinar/malaysiacrime), which is archived now. Sinar's copy was itself a fork of [zuLazman/malaysiacrime](https://github.com/zuLazman/malaysiacrime). We are 8 students maintaining it for WIF3005 Software Maintenance and Evolution at Universiti Malaya. We split the work into work packages (WP1 to WP8), and this README is part of WP2.
   8 | 
   9 | People use it to report a crime with a headline, date, place, details and a point on the map. You can browse the reports on the home page, or sorted by latest update or latest comment. Each report shows its comments, but the original author turned off new comments in 2011. You can also subscribe to an area of the map with your email to hear about new reports there, or follow them through GeoRSS feeds (RSS with the map position in it).
  10 | 
  11 | WP3 and WP4 changed the map from Google Maps to Leaflet and OpenStreetMap on the home page, the report pages and the subscribe pages. Two pages were left out, Commented and Recently updated. They still use Google Maps API v2, which Google shut down, so their map is empty. The list of reports on them still works though.
  12 | 
  13 | ## Run it with Docker
  14 | 
  15 | We use Docker because the project needs Python 2.7 and Django 1.3.1, and in Tutorial 3 some of us on Python 3 couldn't install it. The container already has the right versions, so you don't need Python or Django on your own computer.
  16 | 
  17 | You need two things:
  18 | 
  19 | - [Git](https://git-scm.com/downloads). Check it with `git --version`.
  20 | - [Docker Desktop](https://www.docker.com/products/docker-desktop/). Open it and wait until the bottom-left corner says Engine running. Then check it with `docker compose version`.
  21 | 
  22 | Type the commands below in a terminal. On Windows you can use PowerShell or Command Prompt, and on macOS or Linux use Terminal.
  23 | 
  24 | ### Steps
  25 | 
  26 | 1. Download the code:
  27 | 
  28 |    ```bash
  29 |    git clone https://github.com/yy-y22/malaysiacrime.git
  30 |    ```
  31 | 
  32 | 2. Go into the project folder:
  33 | 
  34 |    ```bash
  35 |    cd malaysiacrime
  36 |    ```
  37 | 
  38 | 3. Set a secret key. Django uses it to sign cookies and other data, and the project won't start without it. You have to set it in every new terminal before any `docker compose` command, and that includes the second terminal you open for the tests. On your own computer any long random text is fine, and it can be different each time.
  39 | 
  40 |    In PowerShell:
  41 | 
  42 |    ```powershell
  43 |    $env:SECRET_KEY = [guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")
  44 |    ```
  45 | 
  46 |    In Command Prompt:
  47 | 
  48 |    ```bat
  49 |    set SECRET_KEY=%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%
  50 |    ```
  51 | 
  52 |    On macOS or Linux:
  53 | 
  54 |    ```bash
  55 |    export SECRET_KEY="$(openssl rand -hex 32)"
  56 |    ```
  57 | 
  58 |    If you skip this, Docker stops with `required variable SECRET_KEY is missing a value`. Don't save your key in any file in the repository. WP5 added this step, and [MAINTENANCE_CSRF_SECURITY.md](MAINTENANCE_CSRF_SECURITY.md) explains why.
  59 | 
  60 | 4. Build the container and start the website:
  61 | 
  62 |    ```bash
  63 |    docker compose up --build
  64 |    ```
  65 | 
  66 |    The first time takes a few minutes, because Docker has to download Python 2.7 and install the packages. It's ready when you see:
  67 | 
  68 |    ```text
  69 |    Development server is running at http://0.0.0.0:8000/
  70 |    Quit the server with CONTROL-C.
  71 |    ```
  72 | 
  73 | 5. Open http://127.0.0.1:8000 in your browser. You should see the home page with a menu at the top and a map of Malaysia.
  74 | 
  75 | 6. To stop it, go back to the terminal and press `Ctrl` + `C`.
  76 | 
  77 | After the first time, `docker compose up` without `--build` is enough. Only add `--build` again if someone changed `requirements.txt` or the `Dockerfile`.
  78 | 
  79 | If you already cloned the project before, get the newest code first with `git checkout master` and then `git pull origin master`.
  80 | 
  81 | ### What happens when the container starts
  82 | 
  83 | Every time the container starts, the `Dockerfile`:
  84 | 
  85 | 1. copies `settings_default.py` to `settings.py`, but only if `settings.py` doesn't exist yet
  86 | 2. runs `python manage.py syncdb --noinput` and `python manage.py migrate`, which create the SQLite database file `dev.db` (or update its tables when someone adds a new migration)
  87 | 3. starts the Django development server on port 8000
  88 | 
  89 | Your project folder is shared with the container. When you edit a template, just refresh the browser. When you edit a `.py` file, the server restarts by itself.
  90 | 
  91 | You will see `settings.py` and `dev.db` appear in your project folder. Both are in `.gitignore`, so Git won't commit them.
  92 | 
  93 | Because `settings.py` is only made when it's missing, it doesn't get later changes to `settings_default.py`. If `settings_default.py` changes, delete `settings.py` and start the container again.
  94 | 
  95 | ### If you ran the project before WP5 was merged
  96 | 
  97 | WP5 changed `settings_default.py` on 15 November 2026. If your `settings.py` is older than that, CSRF protection is still off in it and it still has the old key written inside, so the test `test_create_view_uses_csrf_protection` fails. To fix it:
  98 | 
  99 | 1. Stop the container with `docker compose down`.
 100 | 2. Delete `settings.py` but keep `dev.db`. In PowerShell: `Remove-Item settings.py`. In Command Prompt: `del settings.py`. On macOS or Linux: `rm settings.py`.
 101 | 3. Set `SECRET_KEY` and start the container again. Docker makes a new `settings.py`.
 102 | 
 103 | The first start after WP5 also runs migration `0005`. It turns the edit passwords in your `dev.db` into hashes and there's no way back, so copy `dev.db` somewhere else first if you want to keep the old one.
 104 | 
 105 | ### Add sample data (optional)
 106 | 
 107 | The database starts empty. To add 3 sample reports and 3 comments, start the website, open a second terminal in the project folder, and run:
 108 | 
 109 | ```bash
 110 | docker compose exec web python manage.py loaddata main/fixtures/crimes.json main/fixtures/comments.json
 111 | ```
 112 | 
 113 | It should print `Installed 6 object(s) from 2 fixture(s)`. Then open http://127.0.0.1:8000/recent/updated/ to see the reports.
 114 | 
 115 | The sample comments put the reports in the Commented list, but they don't show on the report pages. The comment file links them to the wrong type of object (see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#things-to-know-before-you-change-code)).
 116 | 
 117 | ## Run the tests
 118 | 
 119 | Start the website first. Then open a second terminal, go to the project folder, set `SECRET_KEY` in it (step 3), and run:
 120 | 
 121 | ```bash
 122 | docker compose exec web python manage.py test crime main monitor
 123 | ```
 124 | 
 125 | `docker compose exec web` runs a command inside the running container, and this one tests the `crime`, `main` and `monitor` apps. Django makes a separate database for the tests, so your `dev.db` stays the same.
 126 | 
 127 | Right now the result looks like this (your time will be different):
 128 | 
 129 | ```text
 130 | Ran 48 tests in 7.499s
 131 | 
 132 | FAILED (errors=1)
 133 | ```
 134 | 
 135 | 47 tests pass. The 1 error is `test_get_sitemap` (`TemplateDoesNotExist: sitemap.xml`). We already know about it, and it's in the list in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#things-to-know-before-you-change-code).
 136 | 
 137 | We left `feeds` out of the command because it isn't in `INSTALLED_APPS`, so `manage.py test feeds` fails. Its only test checks that 1 + 1 = 2 anyway. WP6 will replace it with real tests.
 138 | 
 139 | ## Useful commands
 140 | 
 141 | Run these from the project folder, after you set `SECRET_KEY` in that terminal.
 142 | 
 143 | | Command | What it does |
 144 | | --- | --- |
 145 | | `docker compose up --build` | Build the container and start the website. |
 146 | | `docker compose up -d` | Start the website in the background so you can keep using the terminal. |
 147 | | `docker compose logs -f web` | Show the server output. Press `Ctrl` + `C` to stop watching. |
 148 | | `docker compose down` | Stop and remove the container. Your code and `dev.db` stay. |
 149 | | `docker compose exec web python manage.py test crime main monitor` | Run the tests. |
 150 | | `docker compose exec web python manage.py shell` | Open a Python shell with the project loaded. |
 151 | 
 152 | ### Start again with an empty database
 153 | 
 154 | 1. Stop the container:
 155 | 
 156 |    ```bash
 157 |    docker compose down
 158 |    ```
 159 | 
 160 | 2. Delete the database file. In PowerShell:
 161 | 
 162 |    ```powershell
 163 |    Remove-Item dev.db
 164 |    ```
 165 | 
 166 |    In Command Prompt:
 167 | 
 168 |    ```bat
 169 |    del dev.db
 170 |    ```
 171 | 
 172 |    On macOS or Linux:
 173 | 
 174 |    ```bash
 175 |    rm dev.db
 176 |    ```
 177 | 
 178 | 3. Run `docker compose up` again. It makes a new, empty `dev.db`.
 179 | 
 180 | ## Pages to try
 181 | 
 182 | | Address | Page |
 183 | | --- | --- |
 184 | | http://127.0.0.1:8000/ | Home page. The newest reports, 20 per page, in a list and on the map. |
 185 | | http://127.0.0.1:8000/crime/create/ | Report a crime. Move the map until the pin in the centre is on the right place. |
 186 | | http://127.0.0.1:8000/recent/updated/ | Recently updated reports (map is empty) |
 187 | | http://127.0.0.1:8000/recent/commented/ | Recently commented reports (map is empty) |
 188 | | http://127.0.0.1:8000/monitor/subscribe/ | Subscribe to an area (sending the form gives an error page, see below) |
 189 | | http://127.0.0.1:8000/feeds/latest.xml | GeoRSS feed of the newest reports |
 190 | 
 191 | ## Known problems
 192 | 
 193 | - The map on the Commented and Recently updated pages is empty, because those two pages still use Google Maps API v2. No work package covers them yet.
 194 | - You can't post comments. The comment form on the report page is turned off in the template.
 195 | - http://127.0.0.1:8000/admin/ and http://127.0.0.1:8000/sitemap.xml show an error page (`TemplateDoesNotExist`).
 196 | - Sending the subscribe form shows an error page (`NameError`). The subscription still gets saved, but the confirmation email can't be sent because the container has no email server, and `monitor/views.py` is missing the import it needs to handle that error.
 197 | - Please don't put this version on the internet. WP5 fixed the CSRF, `SECRET_KEY` and password problems, but the site still runs on Django 1.3.1, which hasn't had security updates for years.
 198 | 
 199 | The full list, with file names and line numbers, is in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#things-to-know-before-you-change-code).
 200 | 
 201 | ## Project layout
 202 | 
 203 | ```text
 204 | malaysiacrime/
 205 | ├── crime/                 # Crime model and report pages (create, show, edit)
 206 | ├── main/                  # Home page, recent lists, about, search, sitemap
 207 | ├── feeds/                 # GeoRSS feeds
 208 | ├── monitor/               # Area subscriptions and the send_all email command
 209 | ├── templates/             # HTML templates used by the running site
 210 | ├── static/                # CSS, images and map icons
 211 | ├── docs/                  # Architecture overview and diagram
 212 | ├── wp7_evidence/          # Speed test results from WP7
 213 | ├── MAINTENANCE_CSRF_SECURITY.md  # WP5 report: CSRF, SECRET_KEY, passwords
 214 | ├── WP7_REPORT.md          # WP7 report: Commented list fix, 20 reports per page
 215 | ├── settings_default.py    # Settings template (copied to settings.py)
 216 | ├── urls.py                # Root URL routes
 217 | ├── manage.py              # Django command-line tool
 218 | ├── requirements.txt       # Django 1.3.1, South 0.7.3, Markdown 2.0.3
 219 | ├── Dockerfile             # Python 2.7 image and start-up steps
 220 | └── docker-compose.yml     # Runs the "web" container on port 8000
 221 | ```
 222 | 
 223 | If you want to know what each app does and how they connect, read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Before you change anything, please read [CONTRIBUTING.md](CONTRIBUTING.md) for our rules on branches, commits, pull requests and labels.
