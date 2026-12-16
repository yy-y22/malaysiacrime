# Impact Analysis: Pause and Resume Crime Alerts

**Student:** Osman Mohammedelamin Elsharief Ahmed  
**Matric number:** 23103329  
**Repository:** `yy-y22/malaysiacrime`  
**Baseline:** `3d58b3077520bdec4b0a13905119274adba012d1`  
**Status:** Draft for review; no feature or migration has been implemented.

## A1 — Change request and classification

Allow subscribers to pause and resume crime-alert emails while retaining their subscription, UUID, email address and monitored area. Keep `/monitor/info/<uuid>/` and its `monitor-info` name; use explicit, CSRF-protected POST actions to set the desired state, while GET remains read-only.

This is **perfective maintenance** under the ISO/IEC 14764 classification: it adds a useful capability to an existing service. It does not correct an established pause/resume defect or adapt the system to a new platform. It is a moderate change because persistence, request handling, templates and recipient selection must change together, without redesigning the application.

Currently, [`Moniton`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/models.py#L3-L20) contains subscription identity and geographic fields but no delivery state. [`information()`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L66-L78) displays the subscription on GET. The [`send_all` command](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/management/commands/send_all.py#L19-L38) considers every subscription; [`unsubscribe()`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L47-L64) deletes one on POST.

The proposed contract is:

- Existing and new subscriptions default active.
- Repeated pause or resume requests remain in the requested state.
- Paused rows are excluded during ordinary recipient selection.
- Resume causes no immediate or special catch-up email.
- Unsubscribe continues to delete the subscription.

This is a realistic, locally specified CR, with no supplied issue URL. The [scope evidence](evidence/team-scope.json) supports the user-authorized selection because no listed teammate owns pause/resume; it does **not** establish explicit teammate confirmation. Gading owns local search. [Supplied PR metadata](evidence/open-prs.json) identifies Modernise work on monitor delivery and model import as integration risks, rather than duplicate ownership of this assignment CR. Modernization, search and other teammates’ changes remain outside scope.

## A2 — Maintenance phase, inputs and decision

Using IEEE 1219 terminology, impact analysis belongs in the **analysis phase**, after problem identification and before design and implementation. For this CR, it receives the requested behavior, baseline source, schema representation, tests, runtime configuration, historical changes and supplied team-scope evidence.

The analysis supports a decision about whether pause/resume is feasible within a bounded change, which components require modification or regression testing, and what effort and deployment risks must be accepted. The recommendation is to proceed to detailed design subject to resolving legacy database adoption and demonstrating protected state transitions.

The evidence base includes [stage 1](responses/01-scope.md), [stage 2](responses/02-dependencies.md), the [assignment rubric](evidence/assignment-brief.txt), captured tool output and pinned source extracts. The [prompt/response log](prompt-log.md) links the actual stages of the model work separately.

The checks recorded in this evidence were assistant-run. Personal verification by the student has not occurred. This report therefore supports review rather than certifying implementation readiness. No publication, feature tests, migration execution, remote artifact URLs or PR creation are established here. The rubric’s eventual branch, committed-image, PR and reviewer requirements remain submission activities.

## A3 — Impact-set definitions

Sets need a consistent unit: the analysis below identifies **component nodes**, sometimes individual symbols, while effort totals use **deduplicated physical files**.

| Set | Plain-language definition | Example for this CR |
|---|---|---|
| SIS — Starting Impact Set | The initial places directly responsible for the requested behavior. | `Moniton`, `information()` and `Command.handle()`. |
| CIS — Candidate Impact Set | Everything predicted to need modification or checking after tracing outward from the starting points. | SIS plus forms, templates, consumers, routes, tests and deployment checks in B3. |
| AIS — Actual Impact Set | Components actually found to require modification or verification during implementation. | Could include the model, sender and both information templates; currently unknown. |
| FPIS — False Positive Impact Set | Predicted candidates later shown unnecessary under the same counting and action convention. | Routes might prove unnecessary to modify, although their compatibility still merits testing. No confirmed FPIS exists. |
| DIS — Discovered Impact Set | Necessary components found later that the candidate analysis missed. | A deployment-specific settings file or scheduler configuration could emerge; currently unknown. |

A predicted retest-only component is not automatically a false positive. Likewise, “no implementation” does not establish an empty DIS. The forecasts in B5 are **not observed AIS, FPIS or DIS counts**.

## A4 — Traceability versus dependency analysis

Traceability follows explicit links between requirements, designs, implementation and tests. For example, “GET must remain read-only” should trace to `information()` and a test asserting unchanged state and timestamps.

Dependency analysis follows structural or behavioral relationships: the sender reads subscription data, the form derives fields from the model, and templates consume view context. It can reveal consequences absent from a written requirement map.

This report mainly relies on **dependency analysis**, because the supplied legacy evidence provides executable code, tests and configuration rather than a complete requirements-to-code traceability matrix. Traceability still connects each proposed action to the frozen CR contract. Historical co-change helps locate candidates, but is neither requirements traceability nor proof of runtime dependence.

## B1 — Starting Impact Set

The SIS contains three behavior owners. Their discovery combines reading the subscription interface, locating its route and following persistence and delivery code.

| ID | Direct target | Evidence and reason |
|---|---|---|
| S1 | `monitor/models.py`, `Moniton`, lines 3–20 | [Fields and timestamps](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/models.py#L3-L20) identify the retained subscription record. Proposed change: persistent active-default delivery state. |
| S2 | `monitor/views.py`, `information()`, lines 66–78 | [Lookup and rendering](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L66-L78) identify the existing information endpoint. Proposed change: explicit desired-state POST handling alongside read-only GET. |
| S3 | `monitor/management/commands/send_all.py`, `Command.handle()`, lines 19–38 | [Recipient iteration](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/management/commands/send_all.py#L19-L38) currently uses `Moniton.objects.all()`. Proposed change: select active subscriptions. |

The database table represented by `Moniton` needs a new state column, but is not counted as an additional source file. Forms, presentation and tests extend the seeds in B3 rather than inflating the SIS.

## B2 — Analysis techniques and evidence

**Technique 1: static AST analysis with source tracing.** The [custom extractor](tools/static_analysis.py) parses Python source from the pinned Git snapshot without importing application code. The captured [JSON inventory](evidence/static-inventory.json) records Python 2.7.18 analysis across 43 Python files, including imports, inheritance, call syntax and relevant strings.

![Static-analysis evidence](evidence/static-analysis.png)

*Browser screenshot of a faithful display of actual captured static-analysis output; this is not a terminal capture.*

The inventory locates model consumers and rendering calls efficiently. However, an expression such as `Moniton.objects.all()` is syntax evidence, not a resolved Django call graph. Wildcard imports, ORM behavior, templates and metaclasses require source interpretation.

A significant example is [`SubscribeForm.Meta`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/forms.py#L6-L20): it binds `Moniton` using an exclusion list. The assistant-run [framework check](evidence/framework-source-check.json) inspected actual tagged [Django 1.3.1 source](https://github.com/django/django/blob/1.3.1/django/forms/models.py#L132-L208), establishing that model fields and exclusions drive generated form fields. Consequently, a proposed editable delivery field must be excluded from public subscription binding. This relationship is framework-source-backed, not established by AST output alone.

**Technique 2: Git history and blame.** The captured [history output](evidence/version-history.txt), with commands recorded in the [manifest](evidence/command-manifest.json), shows relevant associations:

- `ee2a749` changed models, forms, fixtures and tests together.
- `308c353` changed models, fixtures and tests.
- `5812aa2` changed views, routing and an area template.
- Blame identifies the origins of model fields, information rendering and sender selection.

![Version-history evidence](evidence/version-history.png)

*Browser screenshot of a faithful display of actual captured Git output; this is not a terminal capture.*

History is useful for finding coupled maintenance surfaces. Its limitation is that files may co-change for unrelated reasons, while genuine dependencies may never have changed together. The historical area template is therefore a discovery clue, not an automatic present-day edit target.

The supplied stages’ findings were checked against pinned extracts during this assistant analysis. Application execution and personal student verification remain outstanding.

## B3 — Candidate Impact Set and ripple levels

Every adopted row below originated in model suggestions and is marked **[AI-suggested]**. Source checking supports adoption; it does not turn suggestions into implemented results.

**L0** identifies SIS seeds. **L1/L2** indicate the shortest relevant outward semantic impact path from any seed. Relationships include data contracts, dispatch and rendered outputs, not just calls. **N/A** identifies supporting providers or proposed artifacts without a defensible baseline outward distance.

| ID / component | Dependency type | Level / path | Discovery and source evidence | Action |
|---|---|---|---|---|
| S1 [AI-suggested] `Moniton` | Data | L0 | [Model, 3–20](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/models.py#L3-L20); AST/blame | Modify: active-default state |
| S2 [AI-suggested] `information()` | Call/data | L0 | [View, 66–78](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L66-L78) | Modify: protected desired-state POST |
| S3 [AI-suggested] `Command.handle()` | Data | L0 | [Sender, 19–38](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/management/commands/send_all.py#L19-L38) | Modify: active selection |
| C01 [AI-suggested] `SubscribeForm.Meta` | Inheritance/data | L1: S1 → form | [Form, 6–20](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/forms.py#L6-L20); tagged framework check | Modify: exclude state field |
| C02 [AI-suggested] project information template | Data/render | L1: S2 → output | [Template, 24–34](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/templates/monitor/information.html#L24-L34) | Modify: status and POST controls |
| C03 [AI-suggested] app information template | Data/render | L1: S2 → alternate output | [Template, 1–13](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/templates/monitor/information.html#L1-L13); loader configuration | Modify: equivalent controls |
| C04 [AI-suggested] `MonitonTestCase` | Call/data | L1: seeds → tests | [Tests, 13–133](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/tests.py#L13-L133) | Modify: state/default/security tests |
| C05 [AI-suggested] `AreaNotificationTestCase` | Call/data | L1: S3 → tests | [Tests, 139–199](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/tests.py#L139-L199) | Modify: eligibility/boundary tests |
| C06 [AI-suggested] `subscribe()` | Call/data | L1: S1 → consumer | [View, 16–45](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L16-L45), direct save | Retest only: creation/default/email |
| C07 [AI-suggested] `unsubscribe()` | Data | L1: S1 → consumer | [View, 47–64](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L47-L64), lookup/delete | Retest only: both states |
| C08 [AI-suggested] monitor URL patterns | Configuration/call | L1: S2 → dispatch integration | [Routes, 4–15](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/urls.py#L4-L15) | Retest only: route/name preserved |
| C09 [AI-suggested] root URL patterns | Configuration | L2: S2 → C08 → root | [Include, 7–10](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/urls.py#L7-L10) | Retest only: full address |
| C10 [AI-suggested] subscription fixture | Data/co-change | L1: S1 → serialized contract | [Fixture, 1–41](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/fixtures/monitons.json#L1-L41); history | Retest only: omitted-field default |
| C11 [AI-suggested] `MonitonAdmin` | Data/configuration | L1: S1 → registration | [Admin, 3–8](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/admin.py#L3-L8) | Retest only: compatibility |
| C12 [AI-suggested] project subscribe template | Data/render | L2: S1 → C01/C06 → output | [Template, 56–72](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/templates/monitor/subscribe.html#L56-L72) | Retest only: public form |
| C13 [AI-suggested] app subscribe template | Data/render | L2: S1 → C01/C06 → output | [Template, 4–13](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/templates/monitor/subscribe.html#L4-L13) | Retest only: alternate output |
| C14 [AI-suggested] subscription email | Call/data | L2: S1 → C06 → email | [Named links, 3–7](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/templates/monitor/subscribe_email.txt#L3-L7); C06 render call | Retest only: retained UUID links |
| C15 [AI-suggested] notification email | Call/data | L1: S3 → output | [Named links, 20–24](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/templates/monitor/notification_email.txt#L20-L24); S3 render call | Retest only: links/content |
| C16 [AI-suggested] `settings_default.py` | Configuration provider | N/A | [Loaders/CSRF, 58–84](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/settings_default.py#L58-L84) | Retest only: effective configuration |
| C17 [AI-suggested] `Dockerfile` | Configuration provider | N/A | [Runtime/startup, 2–19](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/Dockerfile#L2-L19) | Retest only: installation/adoption |
| C18 [AI-suggested] `requirements.txt` | Configuration provider | N/A | [Pinned versions, 1–3](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/requirements.txt#L1-L3) | Retest only: legacy compatibility |
| N01 [AI-suggested] proposed `monitor/migrations/__init__.py` | Schema packaging | N/A: absent | Captured baseline tree in history evidence | Modify: create proposed package |
| N02 [AI-suggested] proposed `monitor/migrations/0001_initial.py` | Schema baseline | N/A: absent | Existing model; absent monitor migration history | Modify: proposed initial schema |
| N03 [AI-suggested] proposed `monitor/migrations/0002_auto__add_field_moniton_is_active.py` | Schema evolution | N/A: absent | Active-default requirement | Modify: proposed state addition/backfill |

![Baseline dependency graph](graphs/baseline-dependencies.png)

*Planned graph, to be generated from the source-backed relationships above. Baseline arrows mean consumer → provider: root routes → monitor routes → information view; views/form/sender → model; rendering owners → templates.*

![Outward ripple graph](graphs/ripple-impact.png)

*Planned graph, to be generated using the table’s IDs. Ripple arrows mean changed component → potentially affected component. Its inventory is 3 L0, 14 L1, 4 L2 and 6 N/A nodes: 27 candidates. Provider checks and proposed migrations belong in separate supporting groups without invented outward levels.*

These images are references for later generation, not evidence that graph generation occurred during this read-only stage. Rendering-output edges express consequences rather than mechanically reversing every baseline dependency.

## B4 — Hand trace and estimate checks

A real level-2 path is **S2 → C08 → C09**:

1. [`monitor/views.py:66`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L66) defines `information()`.
2. [`monitor/urls.py:4–14`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/urls.py#L4-L14) imports views and binds that function to `monitor-info`.
3. [`urls.py:10`](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/urls.py#L10) includes monitor routes beneath `^monitor/`.

Actual dispatch runs root → monitor routes → view. Outward impact checking runs view → monitor routes → root integration. C09 is L2 because the root does not directly bind `information()`.

A likely **editing false positive** is C08: its dependency is real, but keeping the existing endpoint requires testing rather than changing routes. Similarly, fixture edits may be unnecessary if omitted fields reliably receive the model default.

A possible missed dependency is deployment-specific settings. The Docker startup uses `cp -n`, so default CSRF configuration does not prove existing installations use it. External scheduler overlap policy is another uncertainty: the sender’s cron description establishes intended invocation, not actual scheduling.

Two counting corrections prevent overstatement. `subscribe()` is L1 through direct model persistence, even though a longer path through the form exists. Also, stage 2’s reference to “16” matching source snapshots should not establish coverage: the manifest enumerates **18 source paths**, and no new byte-for-byte comparison was performed in this stage.

## B5 — Size, effort, risk and tool reflection

The deduplicated forecast is:

| Unit | Forecast |
|---|---:|
| Existing physical files to modify | 7 |
| Proposed new migration files | 3 |
| Existing physical files to retest only | 11 |
| Distinct existing files covered | 18 |
| Total physical files including proposed additions | 21 |

The seven edit files are models, views, forms, sender, tests and the two information templates. S2/C06/C07 share `monitor/views.py`; C04/C05 share `monitor/tests.py`. Separate symbols support analysis but do not multiply file totals. The two information templates are separate physical files despite sharing a logical template name.

C08–C18 supply the eleven retest-only files. Modified files also require verification, so the forecast is **10 files to create/change and verification covering 21 files**, not merely eleven tests. No number of individual test cases is implied.

The migration names are illustrative proposals. Captured tree evidence shows no baseline monitor migration package. Fresh installation must create the table correctly; legacy installation must reconcile an existing table with migration history before adding state. South 0.7.3 adoption commands, rollback and database-default behavior remain unverified. The Docker `syncdb`/`migrate` string is not a certified procedure. Schema preparation must precede code reading the new column.

| Future activity | Estimated hours |
|---|---:|
| Persistence and form design | 2–3 |
| View and two information templates | 3–5 |
| Sender filtering | 1–2 |
| Migration/adoption investigation | 4–8 |
| Regression and integration verification | 4–7 |
| Review and documentation | 1–2 |
| **Total** | **15–27** |

These are engineering estimates assuming a usable legacy environment, not recorded work.

Overall risk is **medium**, with **high deployment/data risk** until legacy-table adoption is demonstrated. The main hazards are subscription loss, unintended public form binding, ineffective CSRF protection, inconsistent template paths and delivery races. A recipient filter cannot retract email already selected or in flight.

Proposed feature tests are **unrun**. They should verify:

- Read-only GET; valid protected POST; rejection of missing/invalid tokens, invalid actions and unsupported methods; malformed and nonexistent UUID handling.
- Repeated desired-state actions; retained primary key, UUID, email, bounds, centre, zoom and creation timestamp; deliberate `updated_at` behavior.
- Active backfill, new-row defaults, omitted-field fixtures, fresh installation and representative legacy adoption.
- No public form exposure or injected state binding.
- Both filesystem and app-template paths, because existing tests clear `TEMPLATE_DIRS`.
- Paused exclusion, active delivery, unchanged inclusive boundaries and removed-report filtering.
- No immediate resume send; unchanged subscription emails, named links and unsubscribe deletion in either state.

“No catch-up” means no special backlog mechanism. A report created during a pause may still qualify within the next ordinary sender window after resume; the existing cutoff remains unchanged.

AST analysis offers broad, reproducible syntax coverage but cannot resolve dynamic framework behavior. Git history reveals maintenance associations but cannot prove dependencies. Source tracing and the tagged framework check strengthen both techniques; runtime verification and student review are still required before this draft becomes a submission.