# CR: Replace deprecated URL routing with modern Django URL patterns across all apps

## A1. Describe and classify the CR

All five URL configuration files in MalaysiaCrime (`urls.py` and the `urls.py` of `crime`, `main`, `monitor` and `feeds`) are written with the Django 1.x routing API: `from django.conf.urls.defaults import *`, `patterns()`, views given as strings, `direct_to_template` and the old `feed()` view with a `feed_dict`. This CR rewrites them with `path()`, `re_path()` and `include()` from `django.urls` and `TemplateView`, so that every page keeps its current address and URL name on Django 5.2 LTS, which is the target our group chose for Show Progress 3 (Direction A). This is a CR I wrote myself for our migration, so it has no issue link.

I classify it as adaptive maintenance. Under ISO/IEC 14764, adaptive maintenance modifies the software so it stays usable in a changed or changing environment. The routing works on Django 1.3.1, so it is not a fault fix, but the environment around it has moved on: Django 1.3 has had no security fixes since 2013, Python 2.7 since 2020, and every routing API that our URL files use has been removed from current Django. The change is forced by the new platform, not by a new user requirement, which is why it is adaptive and not perfective.

The behaviour of the running system changes in two ways. First, on the target Django the current URL files cannot even be imported. I checked this with a small script in a Python 3.12 virtual environment with Django 5.2: the very first line of every `urls.py` fails with `ModuleNotFoundError: No module named 'django.conf.urls.defaults'`, so Django cannot build its URL resolver and no page loads at all. After the change, every page resolves again. Second, the new patterns match URLs more strictly. The old regexes in `main/urls.py` and `feeds/urls.py` do not escape the dot and `feeds/urls.py` is not anchored, so today the legacy app in our Docker container returns `200` for made-up addresses like `/robotsXtxt`, `/iconsXjs`, `/sitemapXxml` and `/feeds/latestXxml`. With `path('robots.txt', ...)` those return `404`, and the real addresses keep working.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/a1-django52-routing-check.png?raw=true" width="800" alt="a1-django52-routing-check">

*Figure 1: Each routing import used by the project, tried on Django 5.2. Only the sitemap view still exists.*

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/a1-legacy-url-matching.png?raw=true" width="550" alt="a1-legacy-url-matching">

*Figure 2: The legacy app (Django 1.3.1 in Docker) answers addresses that only look like the real ones, because of the unescaped dots.*

## A2. Position impact analysis in the maintenance process

I am using the ISO/IEC 14764 process. Its activities are process implementation, problem and modification analysis, modification implementation, maintenance review and acceptance, migration, and retirement. Impact analysis happens in the problem and modification analysis activity, after the request is received and before anyone edits the code.

For this CR the input is the modification request itself (the CR above, already classified as adaptive), plus what we know about the current system: the source code, the README and `docs/ARCHITECTURE.md` that our team wrote in WP2, the 73 tests from WP6, the git history, and the group's decision in the Show Progress 3 planning notes to move to Django 5.2. Because our whole project is a platform move, the later migration activity in ISO/IEC 14764 is also relevant, and this CR is one of the first pieces of it.

The decision this analysis supports is whether the CR can go ahead as a mostly mechanical change that keeps every URL path and every URL name the same, how much work and risk it carries, and what has to be retested. It also affects the order of work in the group. No page can be tested on Django 5.2 until the URL layer imports, so this CR has to be done before the other members can check their ported views in a browser.

## A3. Define the impact sets

Starting Impact Set (SIS): the components I expect to change directly, found from the CR before tracing any dependencies. For this CR it is the five URL configuration files: `urls.py`, `crime/urls.py`, `main/urls.py`, `monitor/urls.py` and `feeds/urls.py`.

Candidate Impact Set (CIS): the SIS plus everything that might be affected through a dependency on it, found with tools and by reading the code. For this CR it adds the views the patterns call, everything that looks up a URL by its name (the `{% url %}` tags, `redirect()` calls and `Crime.get_absolute_url()`), the feed classes, the test files that load a URL module directly, and settings such as `ROOT_URLCONF`.

Actual Impact Set (AIS): the components that really get modified once the CR is implemented. We only know it for sure afterwards. I expect it to be the five URL files, `feeds/feeders.py`, `crime/models.py`, the import line in three `views.py` files, the templates with `{% url %}` tags and four test files.

False Positive Impact Set (FPIS): items in the CIS that turn out not to need any change. For this CR one example is `recently_commented()` in `crime/models.py`: pyan3 links it to the feeds, but it only builds a query and has nothing to do with routing.

Discovered Impact Set (DIS): items that the CIS missed but that turn out to need changes during the work. For this CR the most likely source is URL paths written as plain text instead of URL names, such as the `Disallow:` lines in `templates/main/robots.txt` and the `link = "/recent/updated/"` strings in `feeds/feeders.py`, which neither tool connects to the URL files.

## A4. Traceability versus dependency analysis

Traceability analysis follows links between different kinds of artifacts, for example from a requirement to the design, the code that implements it and the tests that check it. It answers "which documents and code belong to this requirement". Dependency analysis looks inside the program at how parts rely on each other: which function calls which, where a value is read and written, which files share a name or a setting. It answers "if I change this piece of code, what else in the code is affected".

I mainly rely on dependency analysis. MalaysiaCrime was published in 2009 with no requirements document, no design document and no traceability matrix, and the original developer did not leave a README. The README and architecture overview we have now were written by our team in WP2 and only describe the modules at a high level. So the code is the only reliable record of which page uses which URL. Routing is also a good fit for dependency analysis, because the dependencies are concrete: a pattern points to a view function, and templates and views point back to a pattern by its `name=`. The only traceability I use is light: following a page from its address in a `urls.py` file to the view and template behind it.

## B1. Identify the SIS

| # | Component | File path and lines | What changes | How I found it |
|---|---|---|---|---|
| 1 | Root URLconf | `urls.py` lines 1, 4-5, 7-21, 23-28 | `defaults` import and `patterns()` replaced by a `urlpatterns` list of `path()`; `include(admin.site.urls)` becomes `admin.site.urls` and `admin.autodiscover()` goes; `django.contrib.comments.urls` becomes `django_comments.urls`; the string view `'django.views.static.serve'` is replaced with the `static()` helper, still only when `DEBUG` is on | Reading the CR, then a keyword search for `django.conf.urls.defaults` (one hit in each of the five files) |
| 2 | Crime routes | `crime/urls.py` lines 1, 3, 6-11 | `url(r'^show/(?P<id>\d+)/$', ...)` becomes `path('show/<int:id>/', ...)`, `title` uses `<slug:slug>`; `from views import *` becomes `from . import views`, because Python 3 has no implicit relative imports | Keyword search, then tracing the "Report a Crime" link in `templates/base.html` to `crime-create` |
| 3 | Main routes | `main/urls.py` lines 1, 4, 7, 13-24 | Five `direct_to_template` routes become `TemplateView.as_view(...)`, with `mimetype=` changed to `content_type=` for `icons.js` and `robots.txt`; the unescaped dots in `icons.js$`, `robots.txt$` and `sitemap.xml$` go away with `path()` | Keyword search for `direct_to_template`, and Figure 1, which shows `django.views.generic.simple` no longer exists |
| 4 | Monitor routes | `monitor/urls.py` lines 1-2, 4, 7-15 | Two `direct_to_template` routes become `TemplateView`; the two uuid routes stay as `re_path()` with the same 32-character pattern (see B4 for why the built-in `<uuid:>` converter cannot be used) | Keyword search, then tracing the Monitor tab in `templates/base.html` |
| 5 | Feed routes | `feeds/urls.py` lines 1, 3, 6-14 | The single catch-all `(?P<url>.*).xml$` route with the string view `'django.contrib.syndication.views.feed'` and `feed_dict` becomes three explicit routes: `path('latest.xml', LatestEntries())`, `path('commented.xml', ...)` and `path('updated.xml', ...)` | Figure 1 (`feed` no longer exists in `django.contrib.syndication.views`) and reading `feeds/urls.py` |

The URL names stay exactly as they are (`crime-show`, `crime-title`, `main-index`, `monitor-unsubscribe` and so on), and so do the paths. That decision keeps the ripple small, because everything that reverses a URL by its name keeps working once the API calls are updated.

Some files that mention URLs are not in the SIS on purpose. The three `views.py` files import `django.core.urlresolvers` (which no longer exists), but they depend on routing rather than define it, so they are level 1 in the CIS. Templates with `{% url %}` tags are also level 1, because they only consume URL names.

## B2. Dependency analysis with tools

I used three main techniques: pyan3 as the static analysis tool, a keyword search with `grep` for data dependencies on URL names, and `git log` for co-change history. I used an AI assistant as a fourth, supporting tool and checked everything it said against the code. I also ran two quick dynamic checks (Figures 1 and 2 in A1, and the baseline test run in B5) to confirm what the static tools suggested.

### Tool 1: pyan3 (static call and usage graph)

I ran pyan3 in a Python 3.12 virtual environment on the five URL files, the three view files, `feeds/feeders.py` and `crime/models.py`, using `--uses` so it draws an arrow from each module or function to whatever it uses. I hid the nodes that had no arrows so the graph fits on screen. The graph shows:

- `crime.urls` uses `show`, `title`, `create` and `update` in `crime/views.py`, and three of those use the `Crime` model
- `main.urls` uses `index`, `recent_updated` and `recent_commented`, plus `sitemaps` and `crime_infodict`, which links the sitemap to the `Crime` model
- `feeds.urls` uses the `feeds` dictionary and the three feed classes `LatestEntries`, `CommentedEntries` and `UpdatedEntries`
- `CommentedEntries.items` and `recent_commented` both go through `recently_commented()` to `Crime`

The gaps in the graph matter too. pyan3 printed `monitor\views.py:33: multiple exception types must be parenthesized; leaving this file out of the analysis`, because line 33 still uses the Python 2 form `except smtplib.SMTPException, e:`. So `monitor.urls` has no arrows at all and disappears from the graph, even though it routes to three views. The root `urls.py` also has no arrows, because it includes the app URL files as strings (`include('main.urls')`) and pyan3 only follows real Python names.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b2-1-pyan3-graph.png?raw=true" width="750" alt="b2-1-pyan3-graph">

*Figure 3: pyan3 usage graph of the URL, view, feed and model modules (unconnected nodes hidden)*

### Tool 2: grep keyword search (data dependency on URL names)

Django code and templates refer to a route by the string in its `name=`, which pyan3 cannot see. So I searched for every place that looks up a URL by name, and for the routing settings and test attributes.

The first search found 21 `{% url %}` tags in 11 files. Two of the seven in `templates/base.html` are inside `{# ... #}` comments and the one in `templates/comments/posted.html` is inside a `{% comment %}` block, so 18 tags in 10 files are live. Two of the hits are in plain-text email templates (`monitor/templates/monitor/subscribe_email.txt` and `notification_email.txt`), which I would not have looked at otherwise. All the tags use the Django 1.3 form with an unquoted name, for example `{% url crime-update crime.id %}`. From Django 1.5 the name must be quoted, `{% url 'crime-update' crime.id %}`, so all 10 files need a small edit.

The second search found the Python side:

- `crime/models.py` line 33: `@models.permalink` on `get_absolute_url()`, which reverses `crime-title`. Figure 1 shows `permalink` is gone in Django 5.2.
- `crime/views.py` lines 18, 47 and 68: `redirect(crime)`, which calls `get_absolute_url()`, so the crime pages depend on the `crime-title` name.
- `monitor/views.py` lines 36 and 55: `redirect('monitor-subscribe-done')` and `redirect('monitor-unsubscribe-done')`.
- `crime/views.py` line 3, `main/views.py` line 3 and `monitor/views.py` line 6: `from django.core.urlresolvers import reverse`. A further search for `reverse(` found no calls, so the import is unused, but it still crashes on import in Django 5.2.
- `crime/tests/create_tests.py` line 14, `show_tests.py` line 9, `update_tests.py` line 13 and `monitor/tests.py` line 17: `urls = 'crime.urls'` or `urls = 'monitor.urls'`, which points the test client at one app's URL file.
- `settings_default.py` line 80: `ROOT_URLCONF = 'malaysiacrime.urls'`.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b2-2-grep-url-names.png?raw=true" width="800" alt="b2-2-grep-url-names">

*Figure 4: grep results for `{% url %}` tags and URL-related Python code*

### Tool 3: git log (co-change history)

I listed every file that changed in the same commits as any of the five URL files and counted them. `main/urls.py` changed in 15 commits, more than any other URL file. `monitor/urls.py` changed together with `monitor/views.py` in 6 commits and with `subscribe_email.txt` in 3, which agrees with the grep result that the email templates depend on the monitor URL names. The last commit that touched any URL file is `802fb01` from 2010-08-17, so the routing has not been changed in over 16 years.

The most useful result was for `feeds/urls.py`. It was created in commit `aeed8f5` together with the six templates in `templates/feeds/` (`latest_title.html`, `latest_description.html` and so on), even though nothing in the code mentions those file names. That made me read the old feed framework in the Docker container. In Django 1.3, `django/contrib/syndication/feeds.py` lines 18-19 build the template name from the URL slug: `'feeds/%s_title.html' % slug`. So the word `latest` in the address `/feeds/latest.xml` is what picks `latest_description.html`, which adds the `LOCATION:` line and the Markdown details to each feed item. The new `Feed` class in Django 5.2 has `title_template = None` and does not do this, so `feeds/feeders.py` has to set `title_template` and `description_template` by hand or the feed descriptions silently change.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b2-3-git-cochange.png?raw=true" width="750" alt="b2-3-git-cochange">

*Figure 5: Files that changed together with the URL files, the last URL changes, and the commit that created the feeds app*

### Tool 4: AI assistant (Claude Code)

I used Claude Code in the repository to look for dependencies that the other tools might miss. The prompt was:

> I need to change all the urls.py files in malaysiacrime from the old Django 1.3 style (patterns(), url(), direct_to_template, the feed() view) to path() and re_path() for Django 5.2. The paths and URL names will stay the same. Before I change anything I want to know what else in the project would be affected. Can you go through the code and find:
> 1. code and templates that use the URL names
> 2. views that get arguments from the URL
> 3. settings and tests that point to the URL files
> 4. anything that depends on the URLs but doesn't have "url" in it
>
> Please give the file and line number for each one.

I opened every file and line it gave before using it, and the rows that came from it are marked "AI-suggested" in the B3 table. It pointed out that `TestCase.urls` was removed in Django 1.10, so the four test files need `@override_settings(ROOT_URLCONF=...)`; that the old feed framework picks templates by slug (which git log had also hinted at); that `icons.js` uses `{{ MEDIA_URL }}` on lines 9-10, so the `TemplateView` that replaces `direct_to_template` still needs the media context processor; that `<int:id>` passes an `int` instead of a `str` to `show()` and `update()`; and that a `NoReverseMatch` while rendering the subscribe email would not be caught by the `except` on line 33 of `monitor/views.py`. It also listed the hard-coded paths in `robots.txt` and `feeds/feeders.py` that I discuss in B4.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b2-4-ai-prompt.png?raw=true" width="750" alt="b2-4-ai-prompt">

*Figure 6: AI assistant prompt and response*

## B3. Build the CIS with ripple levels

| Component | Dependency type | Ripple level | How found | Action |
|---|---|---|---|---|
| `urls.py` (root URLconf) | SIS | 0 | Reading the CR, grep for `django.conf.urls.defaults` | Modify |
| `crime/urls.py` | SIS | 0 | grep, UI trace from `base.html` | Modify |
| `main/urls.py` | SIS | 0 | grep for `direct_to_template`, Figure 1 | Modify |
| `monitor/urls.py` | SIS | 0 | grep, UI trace from `base.html` | Modify |
| `feeds/urls.py` | SIS | 0 | Figure 1, reading the file | Modify |
| `ROOT_URLCONF` in `settings_default.py` line 80 | Configuration | 1 | grep | Retest only (update only if the new project skeleton renames the package) |
| Admin URLs and comments URLs included from `urls.py` (`django.contrib.comments` moves to the `django-contrib-comments` package) | Configuration | 1 | Reading `urls.py`, Figure 1 | Retest only (the include line itself is in the SIS) |
| `show()`, `title()`, `create()`, `update()` and the `urlresolvers` import (line 3) in `crime/views.py` | Call and data | 1 | pyan3, grep (AI-suggested: `<int:id>` now passes an `int`; checked, both views only use `id` in `get_object_or_404(Crime, pk=id)`, which accepts either) | Modify line 3, retest the views |
| `index()`, `recent_updated()`, `recent_commented()` and the import on line 3 of `main/views.py` | Call | 1 | pyan3, grep | Modify line 3, retest the views |
| `subscribe()`, `unsubscribe()`, `information()`, the import on line 6 and `redirect()` by name on lines 36 and 55 of `monitor/views.py` | Call and data | 1 | grep (pyan3 skipped this file) | Modify line 6, retest the views |
| `Crime.get_absolute_url()` with `@models.permalink`, `crime/models.py` lines 33-35 | Data (URL name `crime-title`) | 1 | grep | Modify (use `reverse('crime-title', kwargs={'slug': self.slug})`) |
| `LatestEntries`, `CommentedEntries`, `UpdatedEntries` in `feeds/feeders.py` | Call and inheritance | 1 | pyan3 | Modify (new-style `Feed` instances, set `title_template` and `description_template`) |
| `templates/feeds/*.html` (6 files) | Configuration (template name built from the URL slug) | 1 | git log commit `aeed8f5` and Django 1.3 `syndication/feeds.py` lines 18-19 (AI-suggested, checked in the container) | Retest only (files stay, `feeders.py` points to them) |
| 10 templates with live `{% url %}` tags: `templates/base.html`, `crime/create.html`, `crime/show.html`, `crime/update.html`, `main/index.html`, `main/recent_commented.html`, `main/recent_updated.html`, `monitor/subscribe.html`, `monitor/templates/monitor/subscribe_email.txt`, `notification_email.txt` | Data (URL name) | 1 | grep | Modify (quote the URL names) |
| `crime/tests/create_tests.py` line 14, `show_tests.py` line 9, `update_tests.py` line 13, `monitor/tests.py` line 17 | Configuration | 1 | grep (AI-suggested that `TestCase.urls` was removed in Django 1.10, checked: `django/test/testcases.py` in Django 5.2 has no code that reads a `urls` attribute) | Modify (use `@override_settings(ROOT_URLCONF=...)`) |
| `TemplateView` pages: `main/templates/main/icons.js`, `robots.txt`, `about.html`, `search.html`, `subscribe_done.html`, `unsubscribe_done.html` | Configuration | 1 | Reading `main/urls.py` and `monitor/urls.py` (AI-suggested: `icons.js` lines 9-10 need `MEDIA_URL`) | Retest only (check content type and `MEDIA_URL`) |
| `templates/sitemap.xml` and the `sitemaps` dictionary | Call | 1 | pyan3 | Retest only |
| `templates/comments/posted.html` line 16 | Data | 1 | grep | No action (the tag is inside `{% comment %}`) |
| `subscribe_confirm.html`, `unsubscribe_confirm.html`, `unsubscribe_email.txt` | Co-change | 1 | git log | No action (deleted in commit `51146b7`) |
| `{{ crime.get_absolute_url }}` links in `templates/main/index.html` (65, 96), `recent_commented.html` (42, 77), `recent_updated.html` (41, 76), `crime/update.html` (137), `notification_email.txt` (8) | Data | 2 | grep | Retest only |
| `redirect(crime)` in `crime/views.py` lines 18, 47, 68 (goes through `get_absolute_url()`) | Call | 2 | grep, reading the views | Retest only |
| `GenericSitemap` output at `/sitemap.xml` and its test in `main/tests.py` lines 57-79 | Call | 2 | pyan3, reading the test | Retest only |
| Feed item links (Django's `Feed.item_link()` calls `get_absolute_url()`), the 15 tests in `feeds/tests.py` and the commented-feed tests in `main/tests.py` | Call | 2 | Reading the tests | Retest only |
| `subscribe()` line 31 rendering `subscribe_email.txt`, and `send_all.py` line 35 rendering `notification_email.txt` | Call | 2 | grep, reading the code (AI-suggested: a `NoReverseMatch` here is not caught, checked lines 28-33) | Retest only |
| `.github/workflows/tests.yml` line 28 (runs the four test modules) | Configuration | 2 | Reading the CI file | Retest only |
| `recently_commented()` in `crime/models.py` | Call | 2 | pyan3 | No action (false positive, see B4) |

Rows marked "AI-suggested" were first pointed out by the AI assistant (Tool 4), and I checked each one in the code at the file and line given.

The graph shows the ripple from the SIS outwards. Red is the SIS, orange is modify, yellow is retest only and grey dashed boxes are the likely false positives. An arrow from A to B means B depends on A.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b3-ripple-graph.png?raw=true" width="850" alt="b3-ripple-graph">

*Figure 7: Ripple effect graph from the SIS (the source is `b3-ripple-graph.dot` in the same folder)*

## B4. Check your estimate

### Hand trace from the SIS to a level-2 item

I traced the unsubscribe link from `monitor/urls.py` (SIS) through `subscribe_email.txt` (level 1) to `subscribe()` in `monitor/views.py` (level 2).

1. `monitor/urls.py` line 10 defines `url(r'^unsubscribe/(?P<uuid>[\w\d]{32})/$', unsubscribe, name='monitor-unsubscribe')`. The root `urls.py` line 10 mounts it under `monitor/`, so the full address is `/monitor/unsubscribe/<32 characters>/`.
2. `monitor/templates/monitor/subscribe_email.txt` line 7 builds that address by name: `http://www.malaysiacrime.com{%url monitor-unsubscribe uuid %}`. It depends on the name `monitor-unsubscribe` and on the pattern accepting whatever is in `uuid`.
3. `subscribe()` in `monitor/views.py` saves the new subscription with `moniton.uuid = uuid1().hex` on line 25. `uuid1().hex` is 32 hexadecimal characters with no dashes. Then lines 29-31 call `get_template('monitor/subscribe_email.txt').render(Context({'uuid': moniton.uuid}))` and send it with `send_mail()`.

This trace changed my plan for `monitor/urls.py`. My first idea was to use Django's built-in `<uuid:uuid>` converter, but that converter only matches the dashed form (`8-4-4-4-12` characters). With it, `{% url %}` on line 7 would raise `NoReverseMatch` for a dashless 32-character value. That happens inside the `try` on lines 28-33, but the `except` only catches `smtplib.SMTPException` (and `smtplib` is not even imported), so the visitor would get an error page after their subscription was already saved. So the uuid routes stay as `re_path()` with the same 32-character pattern. The trace also showed that the path itself must not change: emails that were already sent contain `/monitor/unsubscribe/<uuid>/`, and those links have to keep working.

### Likely false positive

`recently_commented()` in `crime/models.py` is in the CIS only because pyan3 draws `feeds.urls → CommentedEntries → CommentedEntries.items → recently_commented`. But that arrow points the wrong way for impact: `items()` calls `recently_commented()`, so `recently_commented()` is something the feed uses, not something that depends on the routing. It builds a query from comment IDs and never touches a URL, a URL name or a view argument, so changing the routing cannot affect it. Two smaller false positives came from the other tools: grep matched the `{% url %}` tag in `templates/comments/posted.html`, which sits inside `{% comment %}` and is never rendered, and git log listed `unsubscribe_confirm.html` and two other templates that were deleted in commit `51146b7`.

### Possible missing item (DIS)

Both main tools follow URL names and Python names, so they miss URL paths written as plain text. I found three places like this by reading the code:

- `templates/main/robots.txt` lines 2-6 list `/crime/create/`, `/crime/update/`, `/monitor/subscribe/*`, `/monitor/info/*` and `/monitor/unsubscribe/*`.
- `feeds/feeders.py` lines 8, 28 and 48 set `link = "/"`, `"/recent/commented/"` and `"/recent/updated/"` as plain strings.
- The tests call addresses directly, for example `self.client.get('/feeds/%s.xml' % name)` in `feeds/tests.py` line 52 and `'/create/'` in `crime/tests/create_tests.py` line 26.

As long as every path stays the same, these need no change, which is one more reason the CR keeps the paths. If anyone renames a path during the migration, these places would break silently and would join the DIS. Outside the repository there are also the links in emails already sent to subscribers and any bookmarks or search engine entries, which we cannot update at all.

## B5. Effort, risk and tool reflection

### Size of the change

- Modify: 23 files. That is the 5 SIS files, `crime/models.py`, `feeds/feeders.py`, one import line in each of the 3 `views.py` files, 10 templates with `{% url %}` tags and 4 test files. Most edits are small and mechanical (one import line, quoting a name, changing a test attribute). The real design work is in `feeds/urls.py` with `feeds/feeders.py`, and in `urls.py` for admin, comments and static files.
- Retest only: about 12 components. These are the 10 view functions, the 6 `TemplateView` pages, the 6 feed templates, the sitemap, the `get_absolute_url()` links, the two email paths (`subscribe()` and `send_all.py`), the admin and comments URLs, `ROOT_URLCONF` and the CI workflow.

For retesting we already have the 73 tests from WP6, which all pass on the legacy app (Figure 8). They cover crime, main, monitor and feeds, including the 15 RSS tests and the sitemap test. I would also rerun the request list from Figure 2 to check that the real addresses still return `200` and the look-alike ones now return `404`. My estimate is about two to three days of work for one person, including testing, once the Django 5.2 project skeleton from our lead is in place.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b5-baseline-tests.png?raw=true" width="650" alt="b5-baseline-tests">

*Figure 8: Baseline run of the existing test suite in the legacy Docker container (73 tests, OK)*

### Risk: medium

The edits themselves are mostly mechanical, and keeping every path and URL name the same keeps the ripple to the files listed above. I still rate the risk as medium for three reasons. Routing is the entry point for every page, so one bad import or pattern in any `urls.py` stops the whole site from loading, not just one page. The four test files that use `urls =` have to be changed as part of the same CR, so part of the safety net is being edited at the same time as the code it protects. And some dependencies cannot be checked by tests at all, like the links in emails we already sent. It is not high, because no data or database schema changes and the URL layer is small (5 files, 25 patterns).

### Tool reflection

| Tool | Strength | Limitation |
|---|---|---|
| pyan3 | It builds a real usage graph from the source, resolved the `from views import *` star imports, and found the link from `main/urls.py` to the `Crime` model through `crime_infodict` that I would have missed | It parses with Python 3, so it skipped `monitor/views.py` because of the Python 2 `except` syntax. It cannot see string references such as `include('main.urls')` or templates, so the root URLconf had no arrows, and following its arrows gave the `recently_commented()` false positive |
| grep | It finds the dependencies that live in strings, such as URL names in HTML and in the plain-text email templates, which no Python tool can see | It does not understand context, so it matched tags inside comments, and it misses paths written out as plain text (the DIS in B4). I had to check every match by hand |
| git log | It showed that `feeds/urls.py` was created together with the feed templates, which led me to the slug-based template names, and that the URL files have not changed since 2010 | The history is old and thin (the URL files changed rarely), co-change is not proof of a dependency, and it lists files that no longer exist |
| AI assistant | It knew which Django version removed each feature and found several dependencies quickly, such as `TestCase.urls`, the uuid converter format and `MEDIA_URL` in `icons.js` | It cannot run the code, so nothing it said counted until I checked it in the file, in the Django source in the container, or with the Django 5.2 check script |
