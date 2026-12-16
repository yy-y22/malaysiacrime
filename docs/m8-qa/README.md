# M8: local migration QA and evidence

Prepared by Osman with Codex assistance on **16 December 2026**. Primary maintenance type: **Preventive**. This checkpoint covers local QA, CI coverage and evidence; public deployment is deferred.

## Result

The integrated `modernise` baseline passes **41 tests** on Python 3.13.3 / Django 5.2.20. A separate local candidate combining M4, M5 and M7 passes **84 tests**, including Anas's old/new feed comparison. System checks and migration consistency pass on both snapshots; the candidate collects **196 static files** successfully. Local browser checks exercised the real project templates, report creation/editing, maps, subscription information and unsubscribe. All 20 sampled HTTP routes/assets returned 200; the three feeds and sitemap parsed as XML. Deleted subscription links correctly returned 404.

**The 84-test result belongs to a local integration candidate, not to the currently published `modernise` branch or this PR.** No application code, dependencies, existing tests or teammate branches were changed by M8.

| Snapshot | Commit / construction | Result |
| --- | --- | --- |
| Integrated base | [`bd3542c`](https://github.com/yy-y22/malaysiacrime/commit/bd3542c858d101aa34a5ae3baacf72eafe267a89) | 41 tests, 0 failures/errors/skips |
| Local candidate | `5e305471e2932d2d22cd2174030aabce1913530d`; base plus M4, M5 and M7 below | 84 tests, 0 failures/errors/skips |

Candidate inputs, in merge order:

1. Gading's `modernise-m4-main` at [`378333e`](https://github.com/yy-y22/malaysiacrime/commit/378333ead84f429b8923cd15835664866f867f2b). No PR found at the verification checkpoint.
2. Anas's `modernise-m5-feeds` at [`6a23b24`](https://github.com/yy-y22/malaysiacrime/commit/6a23b247b0f4199dd34167aefbde6c1cb23d10ab), [PR #24](https://github.com/yy-y22/malaysiacrime/pull/24), open at verification.
3. Arkana's `modernise-m7-templates` at [`c1122ff`](https://github.com/yy-y22/malaysiacrime/commit/c1122ffe74e1a5bdc34f6be57588d80359f43748), [PR #25](https://github.com/yy-y22/malaysiacrime/pull/25), open at verification.

All candidate merges completed without conflicts. Its local merge commit is not pushed. Reconstruct from these published source SHAs rather than expecting GitHub to serve the local candidate SHA.

## Evidence

[Machine-readable results](results.json) record commands, source SHAs, timestamps, exit codes, runtimes and evidence hashes. UTC timestamps correspond to 09:52 onward in Asia/Kuala_Lumpur.

- [41-test raw log](evidence/integrated-base-test.log) and [84-test raw log](evidence/local-candidate-test.log).
- [HTTP/XML results](evidence/http-results.json), [database assertions](evidence/browser-db-checks.json), [browser action transcript](evidence/browser-actions.jsonl), and [console email body](evidence/confirmation-email.txt).
- [Homepage](evidence/homepage.png), [new report](evidence/report-detail.png), [wrong-password error](evidence/edit-wrong-password.png), [successful edit](evidence/edit-success.png), [subscription confirmation](evidence/subscribe-confirmation.png), [subscription information](evidence/monitor-information.png), and [unsubscribe result](evidence/unsubscribe-success.png).
- [Test-results image](evidence/test-results.png) is explicitly a browser rendering of actual captured log excerpts, **not a native terminal screenshot**. The complete raw logs remain authoritative.
- [Exact installed packages](evidence/runtime.txt). Direct dependencies follow the existing pinned requirements; M8 did not introduce package upgrades.

All new browser data was synthetic and used a disposable local SQLite database. Email used Django's console backend; no recipient mailbox or real SMTP delivery was tested. Databases and the generated secret are excluded from this PR.

## CI change and test inventory

The existing [modernise CI run](https://github.com/yy-y22/malaysiacrime/actions/runs/49090312243/job/151005066090) passed **24 tests**: the four data-layer tests and 20 monitor tests. It omitted the 17 ported crime feature tests.

M8 adds a separate `M8 integrated-port QA` workflow, leaving the workflow edited by M5/M6 intact. It builds the existing Docker image and runs system checks, migration consistency and all **41 currently integrated tests**. It uses read-only repository permissions, a temporary generated secret and a 15-minute timeout. No fixed-count assertion prevents future tests from being added.

| Area | Integrated-base run | Candidate run | Source of behavior checks |
| --- | ---: | ---: | --- |
| Crime | 17 | 17 | Existing create, CSRF, read, edit, password and forwarded-IP tests |
| Data layer | 4 | 4 | M2 model/importer tests |
| Main | Not yet ported on base | 21 | M4 page, recent-comment, sitemap and pagination tests |
| Monitor | 20 | 20 | Subscription flows and notification rectangle tests |
| Feeds | Not yet ported on base | 22 | 15 legacy behavior tests plus seven M5 port tests |
| Total | **41** | **84** | Counts describe the checked snapshots |

After M4/M5/M7 merge, change the new workflow's test labels to `crime.tests crime.test_data_layer main.tests monitor.tests feeds`, rename the job to describe full migration coverage, and verify that exact integration SHA. Until then, this M8 workflow is not a full-migration gate.

Local execution used the native virtual environment because the Docker daemon was stopped. The Docker workflow is verified separately by hosted CI after publication; local native results do not certify the container build.

## Reproduce the checks

Keep the checkout directory named `malaysiacrime` because the application imports that package. Create a Python 3.13 virtual environment outside the checkout, activate it and install `requirements.txt`. Set a new local secret without printing it:

```sh
export SECRET_KEY="$(openssl rand -hex 32)"
python -m pip install -r requirements.txt
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test crime.tests crime.test_data_layer monitor.tests --noinput --verbosity=2
```

For the candidate, use a separate worktree from the pinned base and merge the three pinned source SHAs in the order above. Do not merge them into your M8 delivery branch. Then run:

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test crime.tests crime.test_data_layer main.tests monitor.tests feeds --noinput --verbosity=2
python manage.py collectstatic --noinput
```

`collectstatic` writes generated files under `STATIC_ROOT`; keep them outside commits. Use a fresh disposable database for browser work, not an existing project snapshot. Set `DATABASE_NAME` to that database and create a temporary, untracked settings module importing `malaysiacrime.settings_default` and overriding `EMAIL_BACKEND` to `django.core.mail.backends.console.EmailBackend`.

```sh
python manage.py migrate --noinput --settings=m8_local_settings
python manage.py loaddata main/fixtures/crimes.json main/fixtures/comments.json --settings=m8_local_settings
python manage.py runserver 127.0.0.1:8001 --noreload --settings=m8_local_settings
```

Place the temporary settings module on `PYTHONPATH`. Tests use Django's separate test database and test email backend.

## Behavior and equivalence checks

| Behavior | Observed modern result | Comparison / qualification |
| --- | --- | --- |
| Create and read report | Browser saved report ID 4 and rendered its permalink/map | Existing crime behavior tests pass; real project templates also exercised |
| Wrong edit password | Visible error; stored headline remained unchanged | Browser plus direct database readback |
| Correct edit password | Headline and permalink updated successfully | Browser plus database readback |
| Homepage / recent lists | Lists, Leaflet maps, markers and application assets render | M7 intentionally replaces the remaining obsolete map implementations |
| Pagination | Existing populated multi-page tests pass | Automated check; no separate populated-page browser rehearsal |
| Feeds | Three endpoints parse; golden comparison test passes | Anas's fixed-data comparison to saved legacy XML, not a fresh legacy runtime run |
| Feed port differences | Control characters removed, malformed addresses rejected, Markdown link handling refined | Intentional differences documented in [M5](https://github.com/yy-y22/malaysiacrime/blob/6a23b247b0f4199dd34167aefbde6c1cb23d10ab/docs/m5-feeds.md) |
| Sitemap | HTTP 200 and valid sitemap XML | M4 behavior tests also pass |
| Subscribe | One record saved, console email generated, server returned 302 | Browser automation timed out during submission; destination verified separately |
| Subscription info / unsubscribe | Info map loads; browser unsubscribe reaches done page; record deleted | Both token URLs return 404 after deletion |
| Notifications | All existing area-boundary tests pass | No real scheduled delivery or external mailbox verification |

The legacy master [historical CI evidence](https://github.com/yy-y22/malaysiacrime/actions/runs/44152682510/job/134284977413) records **73 tests**. The modern README/CONTRIBUTING claim of 58 conflicts with that record and should be reconciled by the documentation owner. No fresh Python 2 run, coverage comparison or performance benchmark was performed here. Higher test counts alone are not proof of equivalence.

## Findings, limitations and owner handoff

| Item | Severity / status | Evidence and next action | Owner |
| --- | --- | --- | --- |
| Full integration pending | Release gate; open | M4 has no PR at checkpoint; M5/M7 remain open. Review/integrate them, then rerun M8 on the published SHA. | Gading, Anas, Arkana, integration maintainer |
| Confirmation links point to old domain | Medium; reproduced, deferred | Subscribe with a synthetic email using console backend. Generated info/unsubscribe links use `www.malaysiacrime.com`, not the local address. See captured email body. Choose/configure the deployment base URL before public deployment. Closed legacy CR branches were not reopened or applied. | M6 with M1; M8 tracks |
| Legacy analytics warnings | Low; reproduced, deferred | Browser transcript records parser-blocking HTTP `ga.js` warnings. Maps and sampled local assets loaded. Decide removal/replacement before deployment. | M7 with M1 |
| Test-count documentation drift | Documentation; open | Existing modern docs say 58; historical CI says 73. Use source-specific results rather than repeating the stale number. | Documentation owner / M8 evidence |
| Non-ASCII-only headline slug | Existing M5 report; not independently reproduced here | M5 documents empty slugs and feed failures; keep separate from this checkpoint's passing fixture cases. | M2/M3 |

Automation limitations: the first browser navigation timed out and succeeded on retry. The subscription click also exceeded the automation timeout; the server later logged its POST/302, the record and email were verified, and the confirmation page was opened separately. A blank screenshot after the browser reset is retained only in the external local working archive and is not presented as a successful page capture. The browser transcript records the reset. No critical/high application failure was reproduced within the sampled flows, but this is not a comprehensive security, accessibility or production-readiness review.

No teammate files were fixed as part of this evidence package. M8 does not establish public deployment readiness, real-data migration acceptance, SMTP delivery or whole-system equivalence.

## Presentation handoff

Suggested explanation: “M8 closed a CI coverage gap: the integrated branch checked 24 tests, while the available crime, data and monitor tests total 41. I ran those successfully. I also combined the pending main, feeds and template work locally and ran all 84 tests, then checked the real pages and report/subscription flows in a browser. That local candidate is not yet the published integration branch. Deployment and the remaining owner checks are still pending.”

Show the homepage and report screenshots, then the raw 41/84 logs. Credit the ports and feed comparison to their package owners. Use the existing [WP8 PR #9](https://github.com/yy-y22/malaysiacrime/pull/9) for earlier contribution history; this M8 checkpoint does not merge or replace it.

Next: obtain peer review of M8, integrate the pending ports through their own PRs, expand/rerun the full CI gate, rehearse real-data import on a copy, then prepare deployment and final metrics. Coverage, dependency scanning, performance measurements, public hosting and final slides/report assembly remain follow-up work.
