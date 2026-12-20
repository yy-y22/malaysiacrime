# M5: feeds app on Django 5.2

The `feeds` app sends the crime reports as RSS with map positions (GeoRSS). There are three feeds: `/feeds/latest.xml`, `/feeds/updated.xml` and `/feeds/commented.xml`.

This is adaptive maintenance, because we moved the app to Python 3.13 and Django 5.2 and kept the same feature. There is also one small corrective fix for control characters.

## What changed

| Old code | New code | File |
| --- | --- | --- |
| `patterns()` and the old `feed` view, which Django removed | One `path()` for each feed | `feeds/urls.py` |
| Django found the templates from the URL | Each class has `title_template` and `description_template` | `feeds/feeders.py` |
| The same four methods copied in three classes | One parent class, `CrimeFeed` (pull up method) | `feeds/feeders.py` |
| `django.contrib.markup`, which Django removed | Our own `markdown` filter | `feeds/templatetags/markup.py` |

We also added `feeds` to `INSTALLED_APPS`, `/feeds/` to the main `urls.py`, and the feeds tests to CI. The templates in `templates/feeds/` are the same as before.

## The Markdown problem

Anyone can write a report, and the details are written in Markdown. The old Markdown library had a safe mode that removed HTML and `javascript:` links. Markdown 3 doesn't have it.

When we tried Markdown 3 without safe mode, all 15 old tests passed, but a report could put a `<script>` in the feed. So our filter removes HTML and unsafe links itself, and `feeds/test_port.py` tests this.

The report page and the comment pages use the same filter, so M7 can keep `{% load markup %}` in those templates.

## Testing

The 15 tests from WP6 pass on the old app and the new app. We only changed the `Comment` import and used a simple 404 page in one test, because the real `404.html` needs M4 and M7.

We also compared the new feeds with the old ones:

1. `feeds/golden/` has 6 sample reports and 5 comments. One report has a script in it, one has Chinese text and one is removed.
2. We loaded them into the old app and saved its three feeds as XML files in the same folder.
3. A test loads the same data in the new app and compares the XML. All three feeds are the same.

With this test there are 7 new tests in `feeds/test_port.py`, so 22 in total. To run them:

```sh
docker compose run --rm --no-deps -T web python manage.py test feeds --noinput
```

If the sample data changes, the XML files must be saved again. Start the old app from commit `3d58b30` (the last legacy version, before `modernise` was merged into `master`) with an empty database, load the two JSON files with `loaddata`, and download the three feeds. In `comments.json`, change `django_comments` to `comments` first, because the old app uses that name.

## What works differently now

- A report with a control character (this can happen with copied text) made a feed that RSS readers couldn't open. Now the character is removed.
- `/feeds/latestXxml` and `/feeds/latest/junk.xml` worked by mistake. Now they give a 404.
- The old safe mode missed links that start with `javascript://`. Now they are removed too.
- The old safe mode also removed some good links, such as Wikipedia links with `Help:Contents` in them. Now they are kept.

## Known problem

If a headline has only Chinese characters, for example, its slug is empty and the feeds give an error 500. The old app has the same problem. It should be fixed in `crime/models.py`, so we left it for M2 and M3.
