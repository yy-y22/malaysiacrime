# M5: port the feeds app to Python 3.13 and Django 5.2

Maintenance type: **Adaptive** (new platform), with one small **corrective** fix (control characters).

The `feeds` app publishes the crime reports as GeoRSS, which is RSS with a map position for each item. It has three feeds: `/feeds/latest.xml`, `/feeds/updated.xml` and `/feeds/commented.xml`. On Django 5.2 the old code can't even be imported.

## What changed

| Legacy (Django 1.3.1) | Now (Django 5.2) | File |
| --- | --- | --- |
| `django.conf.urls.defaults`, `patterns()` and the `syndication.views.feed` function, all removed from Django | One `path()` per feed that calls the feed class | `feeds/urls.py` |
| `from feeders import *` | Explicit relative import | `feeds/urls.py` |
| The old view guessed the template from the URL | `title_template` and `description_template` on each class | `feeds/feeders.py` |
| The same four `item_...` methods copied in three classes | Moved up into one parent class, `CrimeFeed` (pull up method) | `feeds/feeders.py` |
| `django.contrib.markup`, removed from Django | Our own `markdown` filter with the same name | `feeds/templatetags/markup.py` |
| Markdown `safe_mode`, removed from Markdown 3 | A small Markdown extension that does the same job | `feeds/templatetags/markup.py` |
| `django.contrib.comments` in the tests | `django_comments` | `feeds/tests.py` |

Shared files: `feeds` is added to `INSTALLED_APPS`, the `/feeds/` route is added to the root `urls.py`, and CI now runs the feeds tests. The six files in `templates/feeds/` didn't need any change.

## The problem the old tests didn't catch

Report details are Markdown written by anyone who visits the site. The legacy templates use `{{ obj.details|markdown:"safe" }}`, and safe mode removed raw HTML and `javascript:` links. Markdown 3 has no safe mode.

We tried the simple port, calling `markdown.markdown(text)`. All 15 tests from WP6 passed, but a report with `<script>` in it went into the feed unchanged. So the filter in `markup.py` puts safe mode back, and `feeds/test_port.py` checks it.

`crime/show.html`, `comments/posted.html` and `comments/preview.html` load the same filter, so M7 can use it without changing those lines.

## How we checked that the behaviour is the same

1. `feeds/golden/reports.json` has 6 reports and 5 comments. They cover normal Markdown, a script attack, Malay and Chinese text, special XML characters, negative coordinates and a removed report.
2. `feeds/golden/capture_legacy.py` loaded them into the legacy app (`master`, commit `3d58b30`) and saved the three feeds as XML files.
3. `test_feeds_match_the_legacy_xml` loads the same data into the new app and compares the whole XML document with the saved one. Only syntax such as attribute order is ignored.

| Check | Legacy | Modern |
| --- | --- | --- |
| WP6 feed tests | 15 of 15 pass | 15 of 15 pass |
| XML compared with the golden files | recorded here | same for all 3 feeds |
| New tests in `feeds/test_port.py` | not applicable | 9 of 9 pass |
| Both servers running on the same imported data (M2 importer) | 200 on all 3 feeds | 200 on all 3 feeds, same XML |

The assertions in the 15 WP6 tests are unchanged. We changed the `Comment` import, and the unknown-feed test uses a simple 404 page until M4 and M7 are merged, because the shared `404.html` isn't ported yet.

## What is different on purpose

| Case | Legacy | Modern |
| --- | --- | --- |
| A report contains a control character, for example from pasted text | The feed is sent, but it isn't valid XML, so a reader can't open it | The character is removed and the feed works |
| `/feeds/latestXxml` and `/feeds/latest/junk.xml` | 200, because of a loose pattern | 404 |
| Link to `javascript://x/%0aalert(1)` | Kept | Emptied |
| Normal web link with a colon in the path, such as a Wikipedia `Help:Contents` link | Emptied by mistake | Kept |

## Known problem, not fixed here

If a headline has no Latin letters or digits at all, for example only Chinese characters, `slugify()` returns an empty slug. `Crime.get_absolute_url()` then raises `NoReverseMatch`, and any feed that includes the report gives an error 500. The legacy app does the same. The fix belongs in `crime/models.py`, so it needs the M2 and M3 owners.

## Run the checks

```sh
docker compose run --rm --no-deps -T web python manage.py test feeds --noinput
```

To record the golden files again (only needed if `reports.json` changes), check out `master` in another folder, build its image, and run this from the `modernise` folder:

```sh
docker build -t malaysiacrime-legacy ../malaysiacrime-legacy
docker run --rm -e SECRET_KEY=test -v "$PWD/feeds/golden:/golden" malaysiacrime-legacy python /golden/capture_legacy.py
```
