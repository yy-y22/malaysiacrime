# Impact Analysis: Pause and Resume Crime Alerts

**Student:** Osman Mohammedelamin Elsharief Ahmed  
**Matric number:** 23103329  
**Repository:** `yy-y22/malaysiacrime`  
**Baseline:** `3d58b3077520bdec4b0a13905119274adba012d1`  
**Status:** Submitted for review in [PR #29](https://github.com/yy-y22/malaysiacrime/pull/29) with the student's approval. GitHub rendering and evidence links were verified on 16 December 2026. All feature and migration code remains unimplemented.

## A1 — Change request and classification

Allow subscribers to pause and resume crime-alert emails while retaining the same subscription record, UUID, email address and monitored area. Extend the existing `/monitor/info/<uuid>/` endpoint, preserving its `monitor-info` name, with explicit CSRF-protected POST actions; GET remains read-only.

This is **perfective maintenance** under ISO/IEC 14764: it adds a useful capability to an existing service. It neither repairs an established pause/resume defect nor adapts the application to another platform. Its moderate scope spans persistence, request handling, presentation and recipient selection without requiring a system redesign.

The baseline [`Moniton` model](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/models.py#L3-L20) stores subscription identity and geography without delivery state. [`information()`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L66-L78) displays a subscription on GET, while [`Command.handle()`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/management/commands/send_all.py#L19-L38) considers every subscription.

The proposed contract is:

- Existing and newly created subscriptions default active.
- POST specifies the desired state, making repeated pause/resume requests idempotent.
- Ordinary daily recipient selection skips paused subscriptions.
- Resume triggers neither an immediate email nor a special catch-up mechanism.
- Identity and area remain unchanged; unsubscribe continues deleting the record.

This is a locally specified CR without an issue URL. The [team-scope evidence](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/team-scope.json) records authorization to select a non-overlapping CR; it does **not** establish teammate confirmation. Gading owns local search.

**Boundary with Anas's CR (editorial update, 16 December 2026).** Anas's [PR #16](https://github.com/yy-y22/malaysiacrime/pull/16) proposes admin approval before crime reports become public, including eligibility for Monitor alerts. The [captured PR record](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/anas-cr16-boundary.json) records its open status and `master` target at this review. It is a proposed integration dependency, not behavior present in the analysed baseline.

| CR owner | Responsibility | Scope boundary |
|---|---|---|
| Osman: pause/resume | Select active subscriptions and skip paused subscriptions in `Moniton` iteration | Do not add approval fields or change crime eligibility, geographic matching or the existing time window. |
| Anas: admin approval | Select reports eligible for publication and alert delivery | Approval policy and any approval-date semantics belong to Anas's CR; they must preserve the subscription-status filter when integrated. |

The analysis remains pinned to `master` at `3d58b3077520bdec4b0a13905119274adba012d1`. Modernization is outside this analysis. Reusing `send_all.py` does not duplicate the requirement: one CR controls recipients, the other controls report eligibility. No agreement from Anas or implementation of either CR is claimed.

## A2 — Maintenance phase, inputs and decision

In IEEE 1219 terminology, this work belongs to the **analysis phase**, after problem identification and before design and implementation. Inputs are the frozen CR, baseline source and schema representation, tests, configuration, historical changes and supplied ownership information.

The decision is whether pause/resume can proceed as a bounded change, which components need modification or verification, and what effort and risks must be accepted. The recommendation is to proceed to detailed design, conditional on demonstrating safe legacy-table adoption and protected state transitions.

The [original rubric](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/assignment-brief.txt), [scope response](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/responses/01-scope.md), [dependency response](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/responses/02-dependencies.md), [stage-3 draft](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/responses/03-report.md) and [stage-4 review](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/responses/04-review.md) provide the analysis trail. The [prompt log](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/prompt-log.md) is the consolidated package reference; the actual [report prompt](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/prompts/03-report.txt), [review prompt](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/prompts/04-review.txt) and [correction prompt](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/prompts/05-corrected-report.txt) are also directly linked.

The [orchestrator checks](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/orchestrator-checks.json) establish that all **18 pinned source extracts** match the baseline byte for byte and reconcile the inventory counts. These are recorded orchestrator-executed checks, not student verification or runtime acceptance. They supersede the review’s mistaken endorsement of 27 component rows. Implementation, migration execution and feature acceptance remain outstanding. The report, graphs and screenshots have been checked in GitHub, and the report is submitted for review in PR #29; lecturer review remains pending.

## A3 — Impact-set definitions

Component nodes are the counting unit for impact sets. B5 separately deduplicates physical files for effort estimation.

| Set | Meaning | Application to this CR |
|---|---|---|
| SIS — Starting Impact Set | Initial components directly responsible for the requested behavior. | `Moniton`, `information()` and `Command.handle()`. |
| CIS — Candidate Impact Set | Components predicted to require modification or verification, including seeds and supporting candidates. | The 24 rows in B3. |
| AIS — Actual Impact Set | Components ultimately demonstrated to require modification or verification. | Unknown until implementation and validation establish actual obligations. |
| FPIS — False Positive Impact Set | CIS members later shown to require neither modification nor a distinct verification obligation under this convention. | Unknown; C18 is a conditional candidate for exclusion, discussed in B4. |
| DIS — Discovered Impact Set | Necessary components subsequently found outside the CIS. | Unknown; deployment-specific settings could emerge. |

Under consistent units, FPIS corresponds to predicted candidates outside AIS, while DIS contains actual impacts omitted from CIS. An unchanged component already predicted **retest only** is not automatically a false positive. No implementation does not imply empty AIS, FPIS or DIS.

## A4 — Traceability versus dependency analysis

Traceability connects a requirement to its design, implementation and tests. For example, “GET remains read-only” should connect to `information()` and assertions that GET changes neither delivery state nor timestamps.

Dependency analysis follows structural and behavioral relationships: views read model data, ModelForms derive fields from model metadata, and templates consume context. These relationships reveal consequences beyond an explicit requirement map.

Dependency analysis is the principal method here because the supplied legacy material contains code, tests and configuration rather than a complete requirements-to-code matrix. Requirement traceability still explains why each proposed change is necessary. Historical co-change supplies discovery clues, not proof of runtime dependence or requirements traceability.

## B1 — Starting Impact Set

The three seeds were located by following the subscription interface to its route and view, then tracing persistence and ordinary delivery.

| ID | Component and source | Direct impact |
|---|---|---|
| S1 | [`monitor/models.py:3–20`, `Moniton`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/models.py#L3-L20) | Add persistent active-default delivery state while retaining identity and geography. |
| S2 | [`monitor/views.py:66–78`, `information()`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L66-L78) | Add protected desired-state POST handling alongside read-only GET. |
| S3 | [`monitor/management/commands/send_all.py:19–38`, `Command.handle()`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/management/commands/send_all.py#L19-L38) | Replace unrestricted subscription selection with active-only selection. |

S1 implies a database-column change, but the table is not counted as another physical source file. Migration artifacts are separate proposals in B3.

S2 also contains a baseline unsupported-method branch referencing `HttpResponseRedirect` without importing it. The new method-handling design must explicitly handle unsupported methods rather than assuming that branch works. This is within the already selected view edit, not an additional component or an invitation to repair unrelated view defects.

## B2 — Dependency-analysis techniques and evidence

**Static Python AST inventory with source tracing.** The [extractor](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/tools/static_analysis.py) uses `git ls-tree` and `git show` to parse Python from the exact baseline with `ast.parse` and `NodeVisitor`, without importing application code. The [runner](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/tools/run-static-analysis.sh) uses a Python 2 container with read-only mounts and networking disabled. The captured [inventory](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/static-inventory.json) records Python **2.7.18** and **43 Python files**.

![Static-analysis captured-output display](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/static-analysis.png)

*Screenshot of a faithful captured-output display, showing selected actual AST inventory rows. It is not a terminal screenshot or a resolved runtime graph. Raw evidence: [display text](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/static-screen.txt), [complete JSON](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/static-inventory.json) and [display HTML](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/render-static-analysis.html).*

The extractor records imports, inheritance, definitions, call syntax and selected strings. It finds model consumers and rendering owners efficiently, but `Moniton.objects.all()` remains syntax evidence. It does not resolve Django managers, wildcard imports, metaclass behavior, template selection or runtime dispatch.

For example, [`SubscribeForm.Meta`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/forms.py#L6-L20) binds `Moniton` through an exclusion list. The recorded [framework-source check](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/framework-source-check.json) examined tagged [Django 1.3.1 form-generation code](https://github.com/django/django/blob/1.3.1/django/forms/models.py#L132-L208). It supports the conclusion that a proposed editable state field must be excluded from public subscription binding. Explicit template fields alone do not prevent injected POST binding. This conclusion combines baseline and framework-source evidence; it is not an AST-resolved dependency.

**Git history and blame.** The [command manifest](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/command-manifest.json) records baseline-bounded `git log --no-merges`, selected `git show --stat`, line-range `git blame`, and migration-tree inspection. The [captured output](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/version-history.txt) shows:

- `ee2a749`: models, forms, fixtures and tests changed together.
- `308c353`: models, fixtures and tests changed together.
- `5812aa2`: views, routes and an area template changed together.

![Git-history captured-output display](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/version-history.png)

*Screenshot of a faithful captured-output display of actual Git history and blame evidence. It is not a terminal screenshot. Raw evidence: [complete commands/output](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/version-history.txt), [display text](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/history-screen.txt) and [display HTML](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/render-version-history.html).*

Blame locates field origins, information rendering and recipient selection. Co-change suggests maintenance surfaces, but unrelated edits can share a commit and genuine dependencies may never co-change. The historical area template therefore does not automatically become a current edit target. These captured techniques provide documentary evidence, not application execution.

## B3 — Candidate Impact Set and ripple levels

All adopted candidates carry **[AI-suggested]** provenance. Their inclusion is supported by the linked source or explicitly identified prediction.

**L0** denotes seeds. **L1/L2** denote the shortest relevant outward semantic impact path from any seed, including data contracts, dispatch integration, outputs and tests. They are not execution order or raw AST call depth. **N/A** separates upstream provider checks and absent proposed artifacts from baseline outward edges.

| ID / component | Dependency type | Level / path | Discovery and exact evidence | Action |
|---|---|---|---|---|
| S1 [AI-suggested] `Moniton` | Data | L0 | [Model 3–20](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/models.py#L3-L20); AST/blame | Modify: active-default state |
| S2 [AI-suggested] `information()` | Call/data | L0 | [View 66–78](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L66-L78); AST/source | Modify: explicit protected POST |
| S3 [AI-suggested] `Command.handle()` | Data | L0 | [Sender 19–38](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/management/commands/send_all.py#L19-L38); AST/blame | Modify: active selection |
| C01 [AI-suggested] `SubscribeForm.Meta` | Inheritance/data | L1: S1 → C01 | [Form 6–20](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/forms.py#L6-L20); framework check | Modify: exclude state |
| C02 [AI-suggested] project information template | Data | L1: S2 → C02 | [Template 24–34](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/templates/monitor/information.html#L24-L34); render trace | Modify: status/POST controls |
| C03 [AI-suggested] app information template | Data | L1: S2 → C03 | [Template 1–13](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/templates/monitor/information.html#L1-L13); alternate loader | Modify: equivalent controls |
| C04 [AI-suggested] `MonitonTestCase` | Call/data | L1: seeds → C04 | [Tests 13–133](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/tests.py#L13-L133); direct exercises | Modify: state/security regressions |
| C05 [AI-suggested] `AreaNotificationTestCase` | Call/data | L1: S1/S3 → C05 | [Tests 139–199](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/tests.py#L139-L199) | Modify: eligibility/boundaries |
| C06 [AI-suggested] `subscribe()` | Call/data | L1: S1 → C06 | [View 16–45](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L16-L45); direct model save | Retest only: defaults/email |
| C07 [AI-suggested] `unsubscribe()` | Data | L1: S1 → C07 | [View 47–64](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L47-L64); lookup/delete | Retest only: both states |
| C08 [AI-suggested] monitor routes | Configuration/call | L1: S2 → C08 | [Routes 4–15](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/urls.py#L4-L15); binding | Retest only: route/name |
| C09 [AI-suggested] root routes | Configuration | L2: S2 → C08 → C09 | [Include 7–10](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/urls.py#L7-L10) | Retest only: full address |
| C10 [AI-suggested] subscription fixture | Data/co-change | L1: S1 → C10 | [Fixture 1–41](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/fixtures/monitons.json#L1-L41); history | Retest only: omitted-field default |
| C11 [AI-suggested] `MonitonAdmin` | Data/configuration | L1: S1 → C11 | [Admin 3–8](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/admin.py#L3-L8); registration | Retest only: compatibility |
| C12 [AI-suggested] project subscribe template | Data | L2: S1 → C01/C06 → C12 | [Template 56–72](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/templates/monitor/subscribe.html#L56-L72) | Retest only: public form |
| C13 [AI-suggested] app subscribe template | Data | L2: S1 → C01/C06 → C13 | [Template 4–13](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/templates/monitor/subscribe.html#L4-L13) | Retest only: alternate form |
| C14 [AI-suggested] subscription email | Call/data | L2: S1 → C06 → C14 | [Email 3–7](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/templates/monitor/subscribe_email.txt#L3-L7); render trace | Retest only: UUID links |
| C15 [AI-suggested] notification email | Call/data | L1: S3 → C15 | [Email 20–24](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/templates/monitor/notification_email.txt#L20-L24); render trace | Retest only: links/content |
| C16 [AI-suggested] `settings_default.py` | Configuration provider | N/A | [Loaders/CSRF 58–84](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/settings_default.py#L58-L84) | Retest only: effective settings |
| C17 [AI-suggested] `Dockerfile` | Configuration provider | N/A | [Runtime/startup 2–19](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/Dockerfile#L2-L19) | Retest only: install/adoption |
| C18 [AI-suggested] `requirements.txt` | Configuration provider | N/A | [Pins 1–3](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/requirements.txt#L1-L3) | Retest only: compatibility; conditional |
| N01 [AI-suggested] proposed `monitor/migrations/__init__.py` | Configuration | N/A: proposed | [Captured baseline tree](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/version-history.txt); package absent | Modify: create package |
| N02 [AI-suggested] proposed `monitor/migrations/0001_initial.py` | Data | N/A: proposed | Baseline model and absent migration history | Modify: create schema baseline |
| N03 [AI-suggested] proposed `monitor/migrations/0002_auto__add_field_moniton_is_active.py` | Data | N/A: proposed | Active-default requirement | Modify: create state migration |

![Baseline dependency relationships](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/graphs/baseline-dependencies.png)

*Baseline relationship diagram: focused source-backed dependency paths, with arrows directed from consumer → provider, including root routes → monitor routes → views, model consumers → model, and rendering owners → templates. Not every existing candidate component is individually drawn. C16–C18 are configuration providers, not outward ripple levels. Proposed N01–N03 are absent from the baseline and excluded from this diagram.*

![Semantic outward ripple impact](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/graphs/ripple-impact.png)

*Ripple diagram: changed component → potentially affected component, using the table’s IDs and typed semantic relationships. Inventory: 24 component rows—3 L0, 11 L1, 4 L2, and 6 N/A comprising 3 providers and 3 proposed artifacts. Supporting groups are separate from baseline outward edges; rendering relationships are consequences, not mechanical reversals of all dependencies.*

## B4 — Hand trace and estimate checks

A real level-2 path is **S2 → C08 → C09**:

1. [`monitor/views.py:66`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L66) defines `information()`.
2. [`monitor/urls.py:4–14`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/urls.py#L4-L14) imports views and binds `information` to `monitor-info`.
3. [`urls.py:10`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/urls.py#L10) includes monitor routes beneath `^monitor/`.

Dispatch runs root → monitor routes → view; outward compatibility checking runs in reverse. C09 is L2 because it includes C08 rather than directly binding the function. Route edits are unnecessary predictions, but route verification remains justified.

**Likely false-positive candidate:** C18’s *separate* verification obligation may be redundant. Exclude it only if implementation changes no dependency pins, package set or relevant API assumptions, and directed migration/runtime tests on the unchanged pinned stack cover every compatibility concern attributed to C18. The exclusion is falsifiable: a required version change, uncovered package-specific behavior or independent installation check keeps C18 necessary. It remains in the conservative forecast pending evidence; FPIS is unknown.

**Possible missed item:** an installation-specific `settings.py` may differ from defaults. Docker startup uses `cp -n`, so existing settings can survive unchanged; baseline defaults cannot establish effective CSRF or loader configuration. An external scheduler’s overlap policy is another possible deployment dependency. Neither uncertainty establishes observed DIS.

The [orchestrator arithmetic](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman_mohammedelamin/docs/impact-analysis/23103329/evidence/orchestrator-checks.json) corrects both the stage-3 caption and the reviewer: **24**, not 27, component rows. Source coverage is **18 matching extracts**; stage 2’s earlier 16-extract comparison had not included Dockerfile and requirements. None of these checks demonstrates runtime behavior.

## B5 — Size, effort, risk and tool reflection

| Counting unit | Forecast |
|---|---:|
| Component rows requiring modification/creation | 11 |
| Component rows requiring retest only | 13 |
| Total component rows | 24 |
| Existing physical files to edit | 7 |
| Proposed new physical files | 3 |
| Existing physical files to retest only | 11 |
| Total deduplicated physical files | 21 |

The seven edit files are models, views, forms, sender, tests and both information templates. S2/C06/C07 share `monitor/views.py`; C04/C05 share `monitor/tests.py`. C08–C18 supply eleven distinct retest-only files. Thus verification concerns all 21 forecast files, including modified and proposed files, without implying 21 individual tests.

Migration names are illustrative. The baseline has no monitor migration package. Fresh installation must create the table; existing installations need safe reconciliation of an existing table with South history before adding state. South adoption commands, rollback and backfill behavior remain unverified. The Docker `syncdb`/`migrate` string is not a certified adoption procedure. Schema preparation must precede code reading the column.

| Future activity | Estimated hours |
|---|---:|
| Persistence and form design | 2–3 |
| View and two information templates | 3–5 |
| Sender filtering | 1–2 |
| Migration/adoption investigation | 4–8 |
| Regression and integration verification | 4–7 |
| Review and documentation | 1–2 |
| **Total** | **15–27** |

These estimates assume a usable legacy environment. Overall risk is **medium**, with **high deployment/data risk** until legacy adoption is demonstrated. Principal hazards are subscription loss, public form binding, ineffective CSRF, inconsistent template paths and delivery races. Filtering cannot retract email already selected or in flight.

**Shared sender integration risk.** Both CRs would modify `Command.handle()` in `monitor/management/commands/send_all.py`, already S3 in this analysis. Pause/resume changes subscription selection (`Moniton.objects.all()` at baseline line 26); admin approval changes report selection (the baseline crime query is at line 23). Nearby edits can cause textual merge conflicts, while a clean merge can still accidentally overwrite one filter. The combined contract is: an alert is sent only for an active subscription with at least one report eligible under the integrated publication rules and the applicable area/time rules.

To reduce conflict, propose the ownership boundary in A1 to Anas before implementation, keep subscription and report selection edits separate, and use separate named test classes or test files. Integrate one CR into `master` first, then update and review the other against that commit. Inspect the final sender to confirm that both filters remain; do not introduce a shared refactor into this pause/resume CR. These are recommended coordination steps, not completed actions.

After both CRs are integrated, run the following combined checks with an otherwise matching report (inside the area and time window and not removed):

| Subscription state | Report eligible under approval policy | Expected result |
|---|---|---|
| Active | Yes | Alert delivered by the normal command |
| Active | No | No alert for that report |
| Paused | Yes | No alert |
| Paused | No | No alert |

These combined tests are conditional on Anas's implementation and remain unrun. Before that integration, standalone pause/resume verification is to use the baseline's existing report eligibility. The shared sender and monitor tests are already in the CIS, so this clarification adds no component or file to the forecast: 24 component rows and 21 unique files remain unchanged. The 15–27 hour estimate covers the standalone pause/resume CR; additional joint integration effort depends on Anas's eventual implementation and must be estimated separately. Overall risk remains medium, with the existing high deployment/data risk and this explicit cross-CR integration risk.

Proposed tests are **unrun**:

- Enforced CSRF checks: valid POST succeeds; missing/invalid tokens fail. Invalid actions, unsupported methods and malformed/nonexistent UUIDs cause no mutation.
- GET preserves state and timestamps. Repeated desired-state requests preserve identity, email, coordinates, bounds, zoom and creation timestamp; define and test `updated_at` behavior deliberately.
- Existing-row backfill, new-row defaults, omitted-field fixtures, fresh installation and representative legacy adoption/rollback.
- Public ModelForm rejects injected state binding. Both filesystem and app-template paths show correct status and protected controls; existing tests clear `TEMPLATE_DIRS`.
- Paused exclusion and active delivery preserve geographic boundaries, removed-report filtering and the existing time cutoff.
- Resume sends nothing immediately; subscription emails, named links and unsubscribe deletion remain compatible in either state.

“No catch-up” excludes special backlog processing. Reports created during a pause may still qualify after resume under the unchanged ordinary cutoff, `created_at__gt=past`; the baseline query adds no explicit upper bound.

AST inspection provides reproducible syntax coverage but cannot resolve dynamic framework behavior. Git history reveals maintenance associations but cannot prove dependencies. Source tracing and the tagged framework check strengthen both techniques without replacing runtime validation. The report, both graphs and both evidence screenshots render correctly on GitHub, and all 46 distinct linked resources returned HTTP 200 in the assistant’s checks on 16 December 2026. This analysis-only report is submitted for review in [PR #29](https://github.com/yy-y22/malaysiacrime/pull/29), with review requested from `suhadaudd11`. The analysis remains based on `master` at `3d58b3077520bdec4b0a13905119274adba012d1`. Feature implementation, migration execution, runtime acceptance and lecturer review remain outstanding; the PR is open and unmerged.