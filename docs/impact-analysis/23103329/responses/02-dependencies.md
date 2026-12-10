Stage 2 forecasts **7 existing files to modify, 3 proposed new files, and 11 retest-only files**. These are proposed implementation targets, not observed changes.

All source references below refer to **`3d58b3077520bdec4b0a13905119274adba012d1`**. The 16 `baseline__*.txt` snapshots match that commit byte for byte. The supplied inventory records actual assistant-executed Python 2.7.18 AST analysis over 43 files; the history evidence contains actual Git output. This rerun performed source/evidence inspection only. No application tests, migrations or delivery checks ran.

**Frozen behavior and starting impact set**

The proposed behavior preserves `/monitor/info/<uuid>/` and `monitor-info`. That endpoint receives explicit, CSRF-protected pause/resume POST actions; GET remains read-only. Actions set the desired state idempotently. Existing and newly created subscriptions default active. Pausing retains the row, UUID, email and monitored area. Ordinary alert selection skips paused rows; resuming triggers no special catch-up send. Unsubscribe continues deleting the subscription.

The **starting impact set (SIS)** contains three behavior owners:

- **S1 — `Moniton`:** persistent delivery state.
- **S2 — `information()`:** state transitions through the existing endpoint.
- **S3 — `Command.handle()`:** ordinary recipient eligibility.

The candidate impact set (CIS) below extends those seeds. **L0** denotes a seed; **L1/L2** denote the shortest relevant semantic impact paths from any seed. These include model contracts, dispatch and rendered outputs—not just function calls. **N/A** denotes configuration/provider verification or proposed artifacts without a baseline ripple distance.

All proposed changes, graph interpretations, effort estimates and verification recommendations are **tool-generated suggestions**, subject to implementation and testing.

| Stable ID | Baseline path / symbol and exact lines | Dependency type | Ripple level / shortest relevant path | Discovery evidence | Proposed action |
|---|---|---|---|---|---|
| S1 | `monitor/models.py:3–20`, `Moniton` | Persistent data contract | L0 | Source fields; AST class/field calls; logged blame | **Modify:** add active-default delivery state |
| S2 | `monitor/views.py:66–78`, `information()` | HTTP/state owner | L0 | GET lookup and rendering; AST calls/strings; blame | **Modify:** explicit desired-state POST; retain read-only GET |
| S3 | `monitor/management/commands/send_all.py:19–38`, `Command.handle()` | Recipient selection | L0 | AST `Moniton.objects.all` at 26; source/blame | **Modify:** select active subscriptions |
| C01 | `monitor/forms.py:6–20`, `SubscribeForm.Meta` | Model-derived public input | L1: S1 → form | Import at 3; `model`/`exclude` at 18–20 | **Modify:** exclude delivery state from subscription input |
| C02 | `templates/monitor/information.html:24–34`, content block | Rendered interface | L1: S2 → template | S2 template name/context at 66,75–78 | **Modify:** status and CSRF-protected POST controls |
| C03 | `monitor/templates/monitor/information.html:1–13` | Alternate rendered interface | L1: S2 → app template | Same logical template name; loader/test configuration | **Modify:** equivalent status/actions |
| C04 | `monitor/tests.py:13–133`, `MonitonTestCase` | Model/view/command verification | L1: seeds → tests | Fixtures at 18; model assertion at 105; command at 111,132 | **Modify:** defaults, transitions, identity and compatibility cases |
| C05 | `monitor/tests.py:139–199`, `AreaNotificationTestCase` | Sender verification | L1: S3 → tests | Model setup at 145–150; command at 152–154 | **Modify:** paused/resumed eligibility alongside boundary cases |
| C06 | `monitor/views.py:16–45`, `subscribe()` | Model/form consumer | L1: S1 → subscribe | Direct save at 23–25; form binding at 16,21–23 | **Retest-only:** active default and unchanged creation/email flow |
| C07 | `monitor/views.py:47–64`, `unsubscribe()` | Identity/deletion consumer | L1: S1 → unsubscribe | UUID lookup at 51; deletion at 53–55 | **Retest-only:** deletion from either delivery state |
| C08 | `monitor/urls.py:7–15`, `urlpatterns` | URL dispatch/reversal | L1: S2 → monitor routes | `views.*` at 4; information route at 14 | **Retest-only:** preserve route/name |
| C09 | `urls.py:7–10`, root `urlpatterns` | URL inclusion | L2: S2 → C08 → root routes | `include('monitor.urls')` at 10 | **Retest-only:** full public address |
| C10 | `monitor/fixtures/monitons.json:1–41` | Serialized model/test input | L1: S1 → fixture contract | Three rows omit delivery state; tests reference fixture | **Retest-only:** omitted field receives active default |
| C11 | `monitor/admin.py:3–8`, `MonitonAdmin`/registration | Framework model consumer | L1: S1 → admin | Model import and registration; AST confirms syntax | **Retest-only:** model/admin compatibility |
| C12 | `templates/monitor/subscribe.html:56–72` | Subscription form output | L2: S1 → C01/C06 → template | Explicit field rendering; C06 template binding | **Retest-only:** unchanged public form |
| C13 | `monitor/templates/monitor/subscribe.html:4–13` | Alternate form output | L2: S1 → C01/C06 → template | App-local form and CSRF token | **Retest-only:** alternate rendering path |
| C14 | `monitor/templates/monitor/subscribe_email.txt:3–7` | Creation output/link compatibility | L2: S1 → C06 → email | Render call at `monitor/views.py:29–32`; named links | **Retest-only:** retained UUID links |
| C15 | `monitor/templates/monitor/notification_email.txt:20–24` | Sender output/link compatibility | L1: S3 → email | Render call at sender 34–36; named links | **Retest-only:** information/unsubscribe links |
| C16 | `settings_default.py:58–84,98–100` | Loader/CSRF/app configuration provider | N/A | Filesystem/app loaders, middleware, processors, template directory | **Retest-only:** configured behavior |
| C17 | `Dockerfile:2,9–11,18–19` | Runtime/startup provider | N/A | Python image, requirements installation, startup sequence | **Retest-only:** fresh/legacy startup assumptions |
| C18 | `requirements.txt:1–3` | Framework/toolchain provider | N/A | Django 1.3.1; South 0.7.3 | **Retest-only:** legacy compatibility |
| N01 | **Proposed** `monitor/migrations/__init__.py` | Migration package | N/A—absent baseline | Logged tree lists no monitor migrations | **Proposed new file** |
| N02 | **Proposed** `monitor/migrations/0001_initial.py` | Pre-change schema baseline | N/A—absent baseline | Existing model plus absent migration history | **Proposed new file:** support installation/adoption design |
| N03 | **Proposed** `monitor/migrations/0002_auto__add_field_moniton_is_active.py` | State schema/default evolution | N/A—absent baseline | Proposed state requirement | **Proposed new file:** active backfill/default |

Different symbols sharing a file are separate analysis nodes, not extra files. S2/C06/C07 share `monitor/views.py`; C04/C05 share `monitor/tests.py`. The two information templates have the same logical loader name but are genuinely different physical files.

**Deduplicated forecast and migration implications**

The **7 existing edit files** are:

`monitor/models.py`, `monitor/views.py`, `monitor/forms.py`, `monitor/management/commands/send_all.py`, `monitor/tests.py`, `templates/monitor/information.html`, and `monitor/templates/monitor/information.html`.

The **11 retest-only files** are C08–C18. C06/C07 require behavioral regression checks, but their shared file is already counted among edits. Thus the bounded forecast covers **18 distinct existing files**, plus **3 proposed files**. Directories are not counted. No feature or migration files were created.

The migration filenames are illustrative proposals, not discoveries or generated results. The logged `git ls-tree` output shows crime migrations but **no monitor migration package**. Merely proposing an “add field” migration overlooks two installation states:

- **Fresh installation:** create the monitor table through an appropriate initial schema, then apply the state addition.
- **Legacy installation:** reconcile the existing monitor table with an initial migration history without recreating it or losing subscriptions, then add/backfill state.

The proposed two-migration design separates those concerns. It still requires confirmation against South 0.7.3. Existing rows must become active; new ORM-created rows must default active; legacy fixture loading must also be checked. Whether a database-level default persists after migration must be established from the eventual migration and actual legacy tool behavior, rather than inferred from a model default.

`Dockerfile:19` currently invokes `syncdb --noinput` followed by `migrate`. That is an observed startup string, **not a certified adoption procedure**. No South command sequence, fake-initial operation or rollback procedure is endorsed from memory. Schema preparation must precede application code that reads the new column, with sender execution coordinated during deployment.

**Traceable level-2 path and graph edges**

An actual baseline level-2 path is:

`information()` **S2** → monitor URL patterns **C08** → root URL patterns **C09**.

Manual trace:

1. `monitor/views.py:66–78` defines `information()`.
2. `monitor/urls.py:4,14` imports views and binds that function to `monitor-info`.
3. `urls.py:10` includes `monitor.urls` beneath `^monitor/`.

In the **dispatch/dependency direction**, root routes → monitor routes → `information()`. In the **outward impact direction**, changing `information()` motivates checking monitor dispatch, then root integration. The latter is L2 because no direct root-to-function binding exists. Route edits are unnecessary under the frozen behavior.

Suggested dependency-graph edges, with types, are:

- Root routes → monitor routes → `information()` — **include/dispatch**, source above.
- `information()` → `Moniton` — **ORM lookup**, `monitor/views.py:71`.
- `subscribe()` → `SubscribeForm` → `Moniton` — **form construction/model binding**, `monitor/views.py:16,21–23`; `monitor/forms.py:18–20`.
- `subscribe()` → `Moniton` — **direct persistence**, `monitor/views.py:23–25`.
- `unsubscribe()` → `Moniton` — **lookup/deletion**, `monitor/views.py:51–54`.
- Sender → `Moniton` and `Crime` — **queries**, sender `23–30`.
- Information view → selected information template — **render**, `monitor/views.py:66,75–78`.
- Sender → notification template → named monitor routes — **render/reversal**, sender `35`; notification template `20–24`.

Suggested outward ripple edges are S1 → form, subscription/deletion consumers, fixture contract, admin and tests; S2 → both information outputs and monitor routes → root routes; S3 → sender tests and notification output. Producer-to-output edges describe output effects; outward impact is not mechanically the reverse of every dependency edge.

Importantly, S1 → form → `subscribe()` is **not** the shortest route to `subscribe()`: its direct model persistence already makes it L1.

**Forecast uncertainty and tool assessment**

A likely **editing false positive** is `monitor/urls.py`: syntax and historical association identify it, but preserving the existing endpoint means regression testing is sufficient. Similarly, fixture edits are not automatically necessary when a verified model default supplies omitted state.

A possible **missed dependency** is deployed configuration: `Dockerfile:19` copies settings only when absent. Correct CSRF configuration in `settings_default.py` therefore does not prove an existing deployment uses it. Actual deployed settings were not inspected. An external scheduler’s overlap policy is another unresolved runtime dependency; sender `15–17` describes cron but does not establish scheduling.

The AST evidence efficiently locates imports, classes, call syntax and template strings across 43 files. Manual inspection resolves important semantics it does not establish: exclusion-based form exposure, template precedence, query eligibility and named-link compatibility. Git history adds useful change associations: `ee2a749` joins models/forms/tests/fixtures; `308c353` joins models/tests/fixtures; `5812aa2` joins views/routes/templates. **Co-change is supporting discovery evidence, not proof of runtime dependence.** AST call syntax likewise is not a resolved call graph.

**Actual AIS, FPIS and DIS remain unknown.** Nothing has been implemented, so there is no observed actual impact set, confirmed false-positive set or discovered missed-impact set. Retest-only decisions are forecasts; DIS cannot be declared empty.

**Effort, risk and proposed verification**

Estimated future effort by activity is: persistence/form design **2–3 hours**; view and two-template changes **3–5 hours**; sender filtering **1–2 hours**; migration/adoption investigation **4–8 hours**; regression and integration verification **4–7 hours**; review/documentation **1–2 hours**. Total: **15–27 engineering hours**, assuming a usable legacy environment. These estimates are not execution records.

Overall risk is **moderate**, with **higher deployment/data risk** until legacy-table adoption is demonstrated. A filtered recipient query cannot retract mail already selected or in flight. The ordinary-selection requirement does not itself guarantee immediate cancellation during an overlapping job.

The following checks are **proposed and unrun**:

- **HTTP/CSRF:** GET changes neither state nor timestamps. Valid POSTs set explicit desired states; repeats remain idempotent. Missing/invalid actions and unsupported methods do not mutate data. Test malformed and nonexistent UUIDs. Use CSRF-enforcing clients to verify rejected missing/invalid tokens and accepted valid tokens.
- **Identity:** pause/resume preserves primary key, UUID, email, bounds, centre, zoom and creation timestamp. Decide and assert transition/repeated-action timestamp behavior because `updated_at` uses `auto_now` (`monitor/models.py:16–17`).
- **Public form:** confirm the delivery field is absent from generated fields and cannot be injected through POST. Explicit template rendering does not itself protect model binding.
- **Both loaders:** test normal filesystem selection and app-local selection with `TEMPLATE_DIRS=()`, as existing tests do at `monitor/tests.py:20–24`. Both information pages need status, explicit controls and tokens. Existing app-template coordinate inconsistencies remain outside this change.
- **Defaults/migrations:** exercise empty and representative legacy databases; preserve row counts and identity; verify active backfill, new-row defaults, omitted-field fixtures, migration history and startup ordering.
- **Delivery/timing:** paused rows produce no ordinary alert; active rows preserve inclusive rectangle boundaries and removed-report filtering. Resume sends nothing immediately. The next ordinary run keeps `created_at__gt=past` (`send_all.py:21–30`), so a report from the pause interval may still qualify within that window—this is not special catch-up delivery. Check selection/send races without claiming cancellation guarantees.
- **Compatibility:** unsubscribe GET still confirms and POST still deletes active or paused rows. Both email templates retain working information/unsubscribe links. Reuse existing subscription, notification, no-crime and area-boundary tests; keep excluded fixes and modernization outside the work.