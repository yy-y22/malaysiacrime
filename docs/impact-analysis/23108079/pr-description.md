# CR: New crime reports wait for admin approval before they are shown to the public

## A1. Describe and classify the CR

New crime reports should wait for an admin to approve them before they appear anywhere public: the home page, the Recent pages, the report page itself, the three RSS feeds, the sitemap and the Monitor alert emails. Until then the reporter sees a "waiting for approval" message. I wrote this CR myself, so it has no issue link.

Today anyone can post a report without an account, and it goes live straight away (Figure 1). For a crime site that means a fake report, an insult or someone's personal details can be public before anyone checks it. After the change, a new report is only public once an admin ticks it as approved in the admin site, so users and subscribers will notice the difference.

I classify it as perfective maintenance, which ISO/IEC 14764 describes as changing the software after delivery to give users an enhancement. The current behaviour is not a fault, because the site was built to publish reports straight away and it does that correctly. The environment has not changed either, so this is a new requirement from the site owner and not corrective or adaptive work.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/a1-report-goes-live.png?raw=true" width="750" alt="a1-report-goes-live">

*Figure 1: A test report I posted on the legacy app in Docker shows up on the home page straight after I submit it.*

## A2. Position impact analysis in the maintenance process

I am using the ISO/IEC 14764 process. Its activities are process implementation, problem and modification analysis, modification implementation, maintenance review and acceptance, migration, and retirement. Impact analysis happens in problem and modification analysis, after the modification request is received and before anyone touches the code.

For this CR the input is the modification request (the CR above, classified as perfective) and what we already know about the system: the source code, the README and `docs/ARCHITECTURE.md` that our team wrote in WP2, the 73 tests from WP6, and the git history. The known-issues table in `docs/ARCHITECTURE.md` turned out to matter here, because it says `/admin/` gives an error page in Docker.

The decision it supports is whether the team should accept the CR and how to build it: an `is_approved` flag on `Crime` like the existing `is_removed` flag, where the alert emails should look for newly approved reports, what has to be retested, and how much effort and risk it carries. It also affects the group, because Gading's search CR and Yun Yu's remove-report CR decide which reports the public can see too, so the order of work matters.

## A3. Define the impact sets

Starting Impact Set (SIS): the parts I expect to change directly, found from the CR before following any dependencies. For this CR that is the `Crime` model in `crime/models.py` (new `is_approved` and `approved_at` fields), a new migration, `CrimeAdmin` in `crime/admin.py`, and `create()` in `crime/views.py` with a new "waiting for approval" template.

Candidate Impact Set (CIS): the SIS plus everything that might be affected through a dependency on it. For this CR it adds every place that picks which reports are public (the home page, Recent pages, report page, feeds, sitemap and alert emails), the two forms, the fixtures and the tests that expect a new report to be public at once.

Actual Impact Set (AIS): what really gets changed once the CR is done. We only know it for sure after the work. I expect it to be the SIS, the views and feeds that filter reports, `send_all.py`, the form `Meta` classes, the fixtures and some tests.

False Positive Impact Set (FPIS): items in the CIS that turn out not to need a change. For this CR one example is `clean_icon()` and `ICONS` in `crime/forms.py`: pyan3 shows them inside the form that uses `Crime`, but they only check the icon name.

Discovered Impact Set (DIS): items the CIS missed that turn out to need changes during the work. For this CR a likely one is the admin site itself, which crashes in our Docker setup, so admins could not approve anything until it is fixed.

## A4. Traceability versus dependency analysis

Traceability analysis follows links between different kinds of artifacts, for example from a requirement to the design, to the code that implements it and to the tests that check it. It answers "which documents and code belong to this requirement". Dependency analysis looks inside the program at how the parts rely on each other: which function calls which, where a field is read and written, which files change together. It answers "if I change this piece of code, what else in the code is affected".

I mainly rely on dependency analysis. MalaysiaCrime came with no requirements document, no design document and no traceability matrix. The README and architecture overview we have now were written by our team in WP2 and only describe the modules at a high level. So the code is the only reliable record of which pages show which reports. This CR is also mostly a data dependency: every query that reads `Crime` for the public has to respect the new flag, and that is something you find by searching the code, not the documents. I use traceability in a light way only, to check the README and `docs/ARCHITECTURE.md` sections that describe posting a report, since those will need a line about approval.

## B1. Identify the SIS

| # | Component | File path and lines | What changes | How I found it |
|---|---|---|---|---|
| 1 | `Crime` model | `crime/models.py` lines 6-24 | Add `is_approved = BooleanField(default=False)` and `approved_at = DateTimeField(null=True)` next to `is_removed` on line 22 | Reading the CR. The model already has `is_removed` for hiding reports, so I looked at how that flag was added (git log, Tool 3) |
| 2 | New migration | `crime/migrations/0006_...py` (new file, after `0005_hash_crime_passwords.py`) | South migration that adds the two columns and marks every existing report as approved, so the site does not go empty after deploying | Listing `crime/migrations/` and reading `0002_auto__add_field_crime_is_removed.py`, which did the same for `is_removed` |
| 3 | `CrimeAdmin` | `crime/admin.py` lines 6-11 | Show `is_approved` in `list_display`, add it to `list_filter`, and add an "Approve selected reports" action that also sets `approved_at` | Reading the CR (the admin is where approval happens), then `crime/admin.py` |
| 4 | `create()` | `crime/views.py` lines 37-56 | Line 47 `return redirect(crime)` sends the reporter to the public report page. It has to show a "waiting for approval" page instead, because that page will now be hidden | Tracing the "Report a Crime" tab in `templates/base.html` to `/crime/create/` and then to `create()` |
| 5 | Waiting page | `templates/crime/pending.html` (new file) | Tells the reporter the report was saved and will appear after an admin approves it | Follows from row 4 |

`title()`, which shows a report page, is not in the SIS even though it obviously needs a filter. I found it by following the dependency from the model, so I put it in the CIS with the other places that read `Crime`.

## B2. Dependency analysis with tools

I used three techniques: pyan3 as the static analysis tool, a keyword search with `grep` for the data dependency on the visibility flag, and `git log` for the history of the `is_removed` flag. I also used an AI assistant as a fourth, supporting tool and checked what it said against the code. A quick dynamic check (Figure 1, Figure 7 and the baseline tests in B5) confirmed what the static tools suggested.

### Tool 1: pyan3 (static call and usage graph)

I ran pyan3 in a Python 3.12 virtual environment on `crime/models.py`, `crime/views.py`, `crime/forms.py`, `crime/admin.py`, `main/views.py`, `main/urls.py`, `feeds/feeders.py` and `monitor/management/commands/send_all.py`, with `--uses` so it draws an arrow from each module or function to what it uses. I hid the boxes that had no arrows so the graph fits on screen. The graph shows that `Crime` is used by:

- `show()`, `title()` and `update()` in `crime/views.py`
- the `Meta` classes of `CrimeCreateForm` and `CrimeUpdateForm`
- `recently_commented()` in `crime/models.py`, which `recent_commented` in `main/views.py` and `CommentedEntries.items` in `feeds/feeders.py` both call
- `main.urls` through `crime_infodict` and `sitemaps`, which is the sitemap
- the `main.views` and `feeds.feeders` modules, and `crime.admin` through `CrimeAdmin`

pyan3 also left a file out. It printed `send_all.py:37: multiple exception types must be parenthesized; leaving this file out of the analysis`, because line 37 still uses the Python 2 form `except smtplib.SMTPException, e:`. That file sends the Monitor alert emails, so the graph misses one of the places that shows reports to the public. The edges to `ICONS` from `clean_icon` are about the crime icon and have nothing to do with this CR.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b2-1-pyan3-graph.png?raw=true" width="750" alt="b2-1-pyan3-graph">

*Figure 2: The pyan3 command with its warning about `send_all.py`, and the usage graph (unconnected boxes hidden)*

### Tool 2: grep keyword search (data dependency on the visibility flag)

pyan3 shows who uses `Crime`, but not which query decides what the public sees. So I searched for every query on `Crime` and every use of `is_removed`, because each place that hides removed reports will also have to hide unapproved ones.

The first search found 16 lines in 8 files. The useful ones are:

- `main/views.py` line 17 (`index()`, home page), line 38 (`recent_updated()`) and lines 44 and 60 (`crime_total = Crime.objects.count()` on both Recent pages, which counts every report, even removed ones)
- `crime/views.py` line 27 (`title()`, the report page), and lines 17 and 62 (`show()` and `update()`, which look up a report by id without any filter)
- `crime/models.py` line 52 (`recently_commented()`)
- `feeds/feeders.py` lines 12 and 52 (`LatestEntries` and `UpdatedEntries`)
- `main/urls.py` line 10 (`crime_infodict`, used by the sitemap)
- `monitor/management/commands/send_all.py` line 23 (alert emails), which pyan3 skipped
- `crime/forms.py` lines 43 and 76: both forms list `is_removed` in `exclude`. A Django `ModelForm` includes every model field that is not excluded, so if `is_approved` is not added there, someone could send `is_approved=on` in a handmade POST and approve their own report.

The second search looked at the tests. Five test classes load fixtures from three files (`crime/fixtures/crimes.json`, `main/fixtures/crimes.json`, `monitor/fixtures/crimes.json`), `main/tests.py` line 92 and `feeds/tests.py` line 30 create reports in code, and `crime/tests/create_tests.py` line 56 expects posting a report to redirect to `/title/terrible-crime/`. With `default=False`, none of those reports would be approved, so many of these tests would fail until the test data sets `is_approved`.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b2-2-grep-visibility.png?raw=true" width="800" alt="b2-2-grep-visibility">

*Figure 3: grep results for the queries on `Crime` and `is_removed`, and for the tests and fixtures that create reports*

### Tool 3: git log (history of the `is_removed` flag)

The best clue for this CR is that the original developer already added a very similar flag. I used `git log -S"is_removed"` to list every commit that added or removed that word, with the files each one changed:

- `c20ef51` (2010-08-16) added `is_removed` to `crime/models.py`, `crime/forms.py` and migration `0002`.
- `023cba2` (same day) added it to the admin columns in `crime/admin.py`.
- `b1aa535` (same day) added the filter to `crime/views.py`, `feeds/feeders.py`, `main/views.py` and `send_all.py`.
- `802fb01` (the next day) added it to the sitemap in `main/urls.py`, which the first round had missed.
- `2513748` (WP7, 2026-11-14) added it to the new `recently_commented()` in `crime/models.py`.

So the same kind of change took four commits over two days in 2010, and the sitemap was only fixed a day later. That gives me a ready-made checklist of files for `is_approved`, and it shows that a place like the sitemap is easy to forget.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b2-3-git-isremoved-history.png?raw=true" width="750" alt="b2-3-git-isremoved-history">

*Figure 4: Commits that added or changed `is_removed`, and the files each one touched*

### Tool 4: AI assistant

I used an AI coding assistant in the repository to look for dependencies the other tools might miss. The prompt was:

> In this repo I want new crime reports to wait for admin approval before the public can see them. Which files and lines would need to change or be retested? Include templates, tests, fixtures and things that are easy to miss.

I opened every file and line it gave before using it, and the rows that came from it are marked "AI-suggested" in the B3 table. Most of its list matched what pyan3 and grep had already found. The new points were:

- The two form `Meta` classes must exclude the new fields, or a user could approve their own report with a handmade POST.
- The fixtures and the reports made in `make_crimes()` and `_create_report()` will be unapproved by default, so many tests will fail.
- `crime_total` on the Recent pages counts every report.
- `show()` leaks the headline of a waiting report. I had marked `show()` as a false positive, so I checked this one carefully (see B4). The AI was right.
- `update()` fills the edit form with the whole report on a GET, so anyone can read a waiting report at `/crime/update/<id>/`.
- The crime tests set `TEMPLATE_DIRS = ()` (`crime/tests/create_tests.py` lines 16-20), so they load the copies in `crime/templates/crime/`. The new waiting page needs a copy there too, or its test fails with `TemplateDoesNotExist`.
- The README sample-data steps (lines 107-113) tell you to open `/recent/updated/` to see the sample reports, which would be empty after the change.
- `/comments/post/` still accepts any report id. The risk is low because the comment form in `show.html` is inside `{% comment %}`, but it should be retested.

It also raised design questions that are not in the code yet, such as whether editing an approved report should send it back for review. I left those for the team to decide.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b2-4-ai-prompt.png?raw=true" width="750" alt="b2-4-ai-prompt">

*Figure 5: AI assistant prompt and response*

## B3. Build the CIS with ripple levels

| Component | Dependency type | Ripple level | How found | Action |
|---|---|---|---|---|
| `Crime` model, `crime/models.py` lines 6-24 | SIS | 0 | Reading the CR | Modify |
| New migration `crime/migrations/0006_...py` | SIS | 0 | Reading migration `0002` | Modify (new file) |
| `CrimeAdmin`, `crime/admin.py` lines 6-11 | SIS | 0 | Reading the CR | Modify |
| `create()`, `crime/views.py` lines 37-56, and new `templates/crime/pending.html` | SIS | 0 | UI trace from "Report a Crime" | Modify |
| `title()`, `crime/views.py` line 27 | Data | 1 | pyan3, grep | Modify (also filter `is_approved=True`) |
| `show()`, `crime/views.py` lines 17-18 | Data and call | 1 | pyan3, grep (AI-suggested: it leaks the headline; checked, line 17 has no filter and line 18 redirects to an address made from the headline) | Modify (filter `is_approved=True` before redirecting) |
| `update()`, `crime/views.py` lines 62 and 68 | Data and call | 1 | pyan3, grep (AI-suggested: a GET shows the whole waiting report; checked, the form only excludes `slug`, `remote_address`, `is_removed` and the dates) | Modify (do not fill the form for a waiting report, and after an edit go to the waiting page, not to a page that is hidden) |
| `CrimeCreateForm.Meta` and `CrimeUpdateForm.Meta`, `crime/forms.py` lines 43 and 76 | Data | 1 | pyan3, grep (AI-suggested: a user could approve their own report; checked, both forms are `ModelForm`s with an `exclude` list) | Modify (add `is_approved` and `approved_at` to `exclude`) |
| `recently_commented()`, `crime/models.py` line 52 | Data | 1 | pyan3, grep, git log `2513748` | Modify |
| `index()` and `recent_updated()`, `main/views.py` lines 17 and 38 | Data | 1 | pyan3, grep, git log `b1aa535` | Modify |
| `crime_total` on the Recent pages, `main/views.py` lines 44 and 60 | Data | 1 | grep (AI-suggested, checked: `Crime.objects.count()` has no filter) | Modify (count public reports only) |
| `LatestEntries.items` and `UpdatedEntries.items`, `feeds/feeders.py` lines 12 and 52 | Data | 1 | pyan3, grep, git log `b1aa535` | Modify |
| `crime_infodict` for the sitemap, `main/urls.py` line 10 | Data | 1 | pyan3, grep, git log `802fb01` | Modify |
| `send_all.py` line 23 (alert emails) | Data | 1 | grep, git log `b1aa535` (pyan3 skipped this file) | Modify (filter approved reports and use `approved_at` for the 24-hour window, see B4) |
| Fixtures `crime/fixtures/crimes.json` (1 report), `main/fixtures/crimes.json` (3), `monitor/fixtures/crimes.json` (4) | Data | 1 | grep (AI-suggested, checked: none of the fixtures has the field, so they would load as unapproved) | Modify (add `is_approved` and `approved_at`) |
| `crime/tests/create_tests.py` line 56 | Call | 1 | grep | Modify (expect the waiting page instead of a redirect) |
| `make_crimes()` in `main/tests.py` line 92 and `_create_report()` in `feeds/tests.py` line 30 | Data | 1 | grep (the AI listed both too) | Modify (the reports they create in code must be approved, or the tests that use them fail) |
| Test copy of the waiting page, `crime/templates/crime/pending.html` (new file) | Configuration | 1 | AI-suggested, checked: `create_tests.py` lines 16-20 set `TEMPLATE_DIRS = ()`, and `crime/templates/crime/` already has its own `create.html`, `show.html` and `update.html` | Modify (new file) |
| Comment posting at `/comments/post/` (included in `urls.py` line 12) | Data | 1 | AI-suggested, checked: the URL is live, but the form in `templates/crime/show.html` lines 61-108 is inside `{% comment %}` | Retest only (check that nobody can comment on a waiting report) |
| `recent_commented()` view, `main/views.py` line 54 | Call | 2 | pyan3 | Retest only (it uses `recently_commented()`) |
| `CommentedEntries.items`, `feeds/feeders.py` line 32 | Call | 2 | pyan3 | Retest only (it uses `recently_commented()`) |
| `/sitemap.xml` output, `templates/sitemap.xml` (checked by `test_get_sitemap` in `main/tests.py` line 57) | Data | 2 | Reading `main/urls.py`, which passes `crime_infodict` to the sitemap | Retest only (a waiting report must not be listed) |
| Templates that list reports: `templates/main/index.html`, `recent_updated.html`, `recent_commented.html` and the "Showing X of Y" line | Data | 2 | Reading the views' context | Retest only |
| `templates/crime/show.html`, and the Cancel link in `templates/crime/update.html` line 137 | Data | 2 | Reading `title()` and `update()` (the Cancel link is AI-suggested, checked: it uses `get_absolute_url`, which will give "Page not found" for a waiting report) | Retest only |
| `monitor/templates/monitor/notification_email.txt` | Data | 2 | Reading `send_all.py` line 35 | Retest only |
| `crime/tests/show_tests.py`, `crime/tests/update_tests.py`, `monitor/tests.py` | Data | 2 | grep (they load the fixtures) | Retest only (they pass again once the fixtures are approved) |
| `.github/workflows/tests.yml` line 28 (runs the four test modules) | Configuration | 2 | Reading the CI file | Retest only |
| README and `docs/ARCHITECTURE.md` sections on posting a report, and the README sample-data steps (lines 107-113) | Configuration | 1 | Light traceability check (AI-suggested for the sample-data steps, checked: line 113 says to open `/recent/updated/` to see the reports) | Modify (one line about approval, and say the sample reports must be approved first) |
| `clean_icon()` and `ICONS` in `crime/forms.py` | Call | 2 | pyan3 | No action (false positive, about the icon only) |

Rows marked "AI-suggested" were first pointed out by the AI assistant (Tool 4), and I checked each one in the code at the file and line given.

The graph shows the ripple from the SIS outwards. Red is the SIS, orange is modify, yellow is retest only, grey dashed boxes are no action or false positives, and the purple box is the possible DIS from B4. An arrow from A to B means B depends on A.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b3-ripple-graph.png?raw=true" width="850" alt="b3-ripple-graph">

*Figure 6: Ripple effect graph from the SIS, drawn in diagrams.net (the source is `b3-ripple-graph.drawio` in the same folder)*

## B4. Check your estimate

### Hand trace from the SIS to a level-2 item

I traced the alert email from the `Crime` model (SIS) through `send_all.py` (level 1) to `notification_email.txt` (level 2).

1. `crime/models.py` line 22 has `is_removed`, and `created_at` on line 23 is set once when the report is saved (`auto_now_add=True`). The CR adds `is_approved` and `approved_at` next to them.
2. `monitor/management/commands/send_all.py` runs from a cron job. Line 22 sets `past = now - timedelta(1)` and line 23 picks `Crime.objects.filter(is_removed=False, created_at__gt=past)`, so only reports created in the last 24 hours. Lines 26-31 keep the ones inside each subscriber's map area.
3. Line 35 renders `monitor/notification_email.txt` with those reports. Lines 5-9 of the template print each headline, location, date and the link from `get_absolute_url`, and the email goes to the subscriber.

The trace changed my plan for `send_all.py`. My first idea was to add `is_approved=True` to line 23 and stop there. But the window on line 23 uses `created_at`. If an admin approves a report more than 24 hours after it was posted, for example after a weekend, it is already outside the window and no subscriber ever gets an email about it. That is why the CR needs the `approved_at` field, and line 23 has to use `approved_at__gt=past`. `monitor/tests.py` lines 107-126 call `send_all` with fixed dates, so the monitor fixtures need `approved_at` values too.

### Likely false positive

pyan3 draws arrows from `clean_icon()` to `ICONS` inside `CrimeCreateForm` and `CrimeUpdateForm`, so they show up next to the forms that use `Crime`. `clean_icon()` only checks that the chosen icon name is in the `ICONS` list. It never reads or writes the visibility of a report, so it needs no change. In Figure 4, git log also listed `75c3646` and `c10180f`, which only mention `is_removed` in the frozen model inside a migration, and `6940f9f`, where the word belongs to the comments in a fixture. Those are false positives too.

My first choice of false positive was `show()`, and I was wrong. I thought it was safe because it only redirects to `title()`, and `title()` will hide unapproved reports. The AI assistant disagreed, so I read it again. Line 17 loads any report by id with no filter, and line 18 redirects to `/crime/title/<slug>/`. The slug is made from the headline (`crime/models.py` line 26). So opening `/crime/show/1/`, `/crime/show/2/` and so on would show the headline of every waiting report in the address bar, even though the page itself is "Page not found". I moved `show()` from false positive to modify.

### Possible missing item (DIS)

The admin site is the one part of the system this CR cannot work without, and none of the tools showed a problem with it. The known-issues table in `docs/ARCHITECTURE.md` says `/admin/` gives error 500 in Docker, and I checked it: it shows `TemplateDoesNotExist at /admin/`, because Django cannot find `admin/login.html` (Figure 7). So in our setup an admin could not approve a single report. That fix is not part of the CR as written and would join the DIS.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b4-admin-error.png?raw=true" width="750" alt="b4-admin-error">

*Figure 7: Opening `/admin/` in our Docker setup gives `TemplateDoesNotExist` for `admin/login.html`, so nobody can log in to approve a report*

Two more items are likely to be missed for the same reason, because they are not in the code yet. Gading's search CR and Yun Yu's remove-report CR will add new queries on `Crime`, and Arkana's CR changes the home page query. If any of them is merged before this CR, its query also needs `is_approved=True`, and no tool can find code that does not exist yet.

## B5. Effort, risk and tool reflection

### Size of the change

- Modify: 19 files. That is `crime/models.py`, the new migration, `crime/admin.py`, `crime/views.py`, the new `pending.html` and its test copy, `crime/forms.py`, `main/views.py`, `main/urls.py`, `feeds/feeders.py`, `send_all.py`, the 3 fixture files, `create_tests.py`, `main/tests.py`, `feeds/tests.py`, the README and `docs/ARCHITECTURE.md`. Most edits are one line (adding a filter or a field to `exclude`). The real work is in the model and migration, the admin action and the `approved_at` window in `send_all.py`.
- Retest only: 9 components, one for each "Retest only" row in B3. They are comment posting, the `recent_commented()` view, `CommentedEntries.items`, the `/sitemap.xml` output, the list templates with "Showing X of Y", `show.html` with the Cancel link in `update.html`, `notification_email.txt`, the tests in `show_tests.py`, `update_tests.py` and `monitor/tests.py`, and the CI workflow.
- Not counted above: the admin site fix from B4. It is a possible DIS, so it is not in the CIS, but if nobody fixes it first it adds at least one more file to modify.

Both lists come from the Action column in B3. A file with any "Modify" row is counted only under modify, even if its other parts just need retesting.

For retesting we have the 73 tests from WP6, and they all pass on the legacy app (Figure 8). They cover the report pages, the Recent pages, all three feeds, the sitemap and the alert emails. I would also post a test report by hand, check it is missing from every public page, approve it in the admin and check it appears, and run `send_all` once to see the email. My estimate is about two days for one person, plus the admin fix from B4 if nobody has done it yet.

<img src="https://github.com/yy-y22/malaysiacrime/blob/assignment_anas/docs/impact-analysis/23108079/b5-baseline-tests.png?raw=true" width="650" alt="b5-baseline-tests">

*Figure 8: Baseline run of the existing test suite in the legacy Docker container (73 tests, OK)*

### Risk: medium

Each edit is small, and the `is_removed` flag gives a pattern to copy. I still rate the risk as medium for three reasons. The change touches every query that shows reports, and one missed query leaks waiting reports to the public. The sitemap was missed in 2010 in exactly this way, and `show()` and `update()` look reports up by id, so they are easy to forget. The migration has to mark the old reports as approved, or the home page, feeds and sitemap go empty for everyone. And the forms must exclude the new field, otherwise the feature can be skipped with a handmade POST. It is not high, because there is no new page for the public, no outside service, and the database change only adds two columns.

### Tool reflection

| Tool | Strength | Limitation |
|---|---|---|
| pyan3 | It showed every function and module that uses `Crime`, including the form `Meta` classes and the link from the feeds and Recent page through `recently_commented()` | It parses with Python 3, so it skipped `send_all.py` and missed the alert emails. It only shows that `Crime` is used, not whether a query filters the public reports, and it gave the `ICONS` false positive |
| grep | It found the exact lines that decide what the public sees, including the counts and the form `exclude` lists that the graph does not explain | It matches text without understanding it, so I had to read every hit, and it cannot find code that does not exist yet (the teammates' CRs) |
| git log | The history of `is_removed` gave a checklist of files for a very similar change, and showed the sitemap being missed the first time | It also lists commits that only mention the word (like `75c3646`), and the history only covers files that existed in 2010 |
| AI assistant | It found risks I had not thought about, such as approving your own report through the form, and it showed that `show()` leaks headlines when I had marked it as a false positive | Its answers sound just as sure when they are wrong, so nothing it said counted until I checked it in the file |
