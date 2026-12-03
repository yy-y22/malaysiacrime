# Impact analysis: preserve subscriptions when confirmation email fails

**Student:** Osman Mohammedelamin Elsharief Ahmed | **Matric:** 23103329

> **Retrospective draft - eligibility pending.** PR #11 was implemented before this report was prepared. Both the student context and the AI assistant already knew the implementation. The baseline-only extraction below is a reconstruction, not an independent pre-implementation prediction. Osman confirmed that no teammate is analysing this CR; lecturer acceptance of retrospective use and Osman’s final review remain pending. This draft must not be represented as a completed, eligible submission until those are resolved.

**CR:** [Implementation PR #11](https://github.com/yy-y22/malaysiacrime/pull/11). **Before:** `3d58b30`. **Implemented:** `2e8139e`. Source links below are pinned to the stated snapshot. This analysis branch contains evidence only; it does not include PR #11’s application changes. PRs #11-#15 remain unchanged and unmerged.

## A1. Describe and classify the CR

When a visitor submits a valid area subscription, keep the saved subscription if confirmation email delivery fails and show an accurate warning instead of a server error or an unconditional email promise. Successful delivery must keep the normal confirmation flow.

This is **corrective maintenance**: it repairs a discovered failure in an existing subscription workflow. In the baseline, `subscribe()` saves the record before sending mail, then names an unimported module in its exception handler. The change repairs failure reporting rather than adding another subscription feature or changing the deployment platform. This classification follows the corrective-maintenance category discussed by the [IEEE Computer Society SWEBOK maintenance chapter](https://swebokwiki.org/Chapter_5:_Software_Maintenance#Categories_of_Maintenance), which explains the ISO/IEC/IEEE 14764 categories.

**Repository evidence:** [monitor/views.py:16](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L16) lines 20-36 and [templates/monitor/subscribe_done.html:7](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/templates/monitor/subscribe_done.html#L7) line 7. The visible difference is a saved-subscription warning on delivery failure.

## A2. Position impact analysis in the maintenance process

Under **IEEE 1219-1998, section 4.2, Analysis**, impact analysis belongs after identification/classification of the modification request and before design and implementation. Its inputs include the validated request, repository information, an initial resource estimate and available project/system documentation. See [IEEE 1219-1998, sections 4.2.1-4.2.2](https://people.eecs.ku.edu/~hossein/Teaching/Stds/1219.pdf).

For this CR, the inputs are the subscription failure description, baseline source, existing subscription tests, template-loader settings and Git history. The decision is whether to accept a small repair that preserves the saved record and changes failure messaging, or defer it. The analysis should identify affected components, test needs, cost and risk before authorising implementation. **In our actual chronology, implementation came first; this report does not claim that process ordering was followed.**

## A3. Define the impact sets

**Counting convention:** one repository file is one technical component; Python modules, templates and tests are included. Documentation is accounted for separately so it is not assigned invented runtime dependencies. The CIS includes the SIS. All sets below concern this CR, not the other four fix PRs.

| Set | Meaning in my own words | Content for this CR |
| --- | --- | --- |
| SIS | The starting locations identified as direct change targets. | `monitor/views.py` and the production `templates/monitor/subscribe_done.html` - 2 files. |
| CIS | The conservative technical candidate set found by tracing from the SIS, including components to change or retest. | The 5 files in B3; the SIS plus URL configuration, subscription tests and the app-local confirmation template. |
| AIS | The files actually modified by the implemented CR within the same technical universe. | `monitor/views.py`, `monitor/tests.py` and both confirmation-template copies - 4 files. This is observed retrospectively. |
| FPIS | Candidates absent from the actual modified-file set; they may still need regression testing. | `monitor/urls.py` - 1 file. Its route contract needs checking, but its source did not change. |
| DIS | Actual technical changes absent from the candidate set. | Empty: all 4 actual technical files were in the reconstructed CIS. No discovery is invented to populate this set. |

Here, `FPIS = CIS - AIS` and `DIS = AIS - CIS`. These are **modification-scope** comparisons, not claims that an unchanged route is irrelevant. In addition, `README.md` and `docs/ARCHITECTURE.md` were anticipated documentation obligations and actually changed. Total implementation diff: **6 files = 4 technical + 2 documentation**. See [machine-readable comparison](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/impact-set-comparison.json).

## A4. Traceability versus dependency analysis

Traceability links a requirement or CR to design, code, tests and documentation. Here, the failure behavior can be traced to PR #11 and its regression tests, but that PR is later implementation evidence, not a pre-existing requirements specification.

Dependency analysis follows structural or behavioral relationships: the subscription view calls mail delivery, routing binds the view, and template configuration determines which confirmation file is rendered. I mainly rely on **dependency analysis**, because the legacy repository has executable code and history but no complete requirements-to-component traceability matrix. The architecture overview is useful context; its statements must be checked against code. I use traceability to link the CR, assertions and user-facing documentation after those dependencies are verified.

## B1. Identify the SIS

| Starting component | How it was located | Baseline finding |
| --- | --- | --- |
| [monitor/views.py:16](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/views.py#L16) `subscribe()` | Trace the subscription POST route and search for `send_mail` / `SMTPException`. | Lines 23-25 save first; lines 29-34 attempt mail and reference `smtplib` without an import; line 36 redirects to the done route. |
| [templates/monitor/subscribe_done.html:7](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/templates/monitor/subscribe_done.html#L7) | Follow `monitor-subscribe-done` through [monitor/urls.py:9](https://github.com/yy-y22/malaysiacrime/blob/3d58b3077520bdec4b0a13905119274adba012d1/monitor/urls.py#L9) line 9 and inspect the configured filesystem template directory. | Line 7 promises an email without knowing the delivery outcome. This is a direct user-visible change target. |

The corresponding `monitor_moniton` table is **not** a schema-change target: the record already exists before delivery. `Moniton` and `SubscribeForm` are regression context; repairing email outcome handling does not require changing their field definitions. Both template selection and these exclusions were checked against baseline source, not assumed from filenames.

## B2. Dependency analysis with tools

### Technique 1: deterministic static analysis using Python 2.7 AST

The committed [analyzer source](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/tools/static_analysis.py) invokes Python 2.7’s `ast.parse` over all **43 Python files** from the fixed Git snapshot. It records imports, definitions, inheritance syntax, calls and selected strings without importing or executing the application. Python 2.7 is necessary because the baseline contains Python 2 exception syntax.

Command, with the existing Python 2.7 runtime:

```bash
python2 docs/impact-analysis/23103329/tools/static_analysis.py
python2 docs/impact-analysis/23103329/tools/static_analysis.py --json
```

[Text output](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/static-analysis.txt) and [full JSON](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/static-analysis.json) preserve the results. The screenshot is a labelled rendering of actual saved output, with no invented rows. It shows `form.save`, `moniton.save`, `send_mail`, `redirect`, the route name and the template identifier. The missing-import conclusion is a separate manual check of imports and the handler. This custom analyzer is a static-analysis tool; it is not a compiler-resolved Django call graph or an independent AI opinion.

![Static analysis output: baseline subscription and routing syntax](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman/docs/impact-analysis/23103329/evidence/static-analysis.png)

### Technique 2: Git version history and blame

The [history transcript](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/version-history.txt) records exact `git log`, `git show` and `git blame` commands restricted to the baseline’s ancestry. Commit `27e3aef` introduced the failure handler and changed only `monitor/views.py`; commit `51146b7` changed the view, routes, models, forms, tests and app-local templates together. Commit `a469b05` later added the production templates and changed the shared base/style files.

This supports inspecting both template trees and routing, but the broad refactor is **weak co-change evidence**, not proof that every file needs modification now. The focused history does not establish a recurring view-to-README or view-to-architecture co-change relationship. Those two documents are tracked separately as maintenance obligations.

![Git history output: failure-handler origin and broad earlier refactor](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman/docs/impact-analysis/23103329/evidence/version-history.png)

### AI assistance and checks

The [prompt and verification record](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/ai-use.md) preserves the relevant user prompts and analysis instructions. **Every CIS row is marked AI-suggested**, including SIS entries, because the assistant helped propose the components and interpret tool results. Each was subsequently checked against the linked source and deterministic output. The tools do not replace Osman’s own review; that attestation remains pending. The extractor itself was AI-assisted, and its limitations and validation checks are disclosed.

## B3. Build the CIS with ripple levels

**Level 0** is the SIS. **Level 1** is a direct callable/configuration or observable-behavior consumer. **Level 2** is reached through the level-1 done-route configuration. This is an impact-propagation model with manually checked framework links, not a statement that Python directly calls HTML. Provider modules used by the SIS are listed separately in B5; their edge direction is not reversed to invent downstream impacts.

| ID / component | Dependency type | Ripple level | How found and checked | Action | AI-suggested |
| --- | --- | --- | --- | --- | --- |
| S1 `monitor/views.py` | SIS / direct change | 0 | AST and manual read: `subscribe()`, lines 20-36. | Modify | Yes |
| S2 `templates/monitor/subscribe_done.html` | SIS / direct change | 0 | Done route + filesystem-loader setting; unconditional message at line 7. | Modify | Yes |
| C1 `monitor/urls.py` | Call / configuration | 1 | AST wildcard import at line 4; subscription callable binding at line 8; done-template binding at line 9. | Retest only | Yes |
| C2 `monitor/tests.py` | Call / data | 1 | `MonitonTestCase.test_post_subscribe`, lines 33-52, consumes the HTTP behavior and follows the done redirect. Extend coverage for failed delivery. | Modify | Yes |
| C3 `monitor/templates/monitor/subscribe_done.html` | Configuration | 2 | Done-template identifier at `monitor/urls.py:9`; app loader at `settings_default.py:60`; isolated tests disable root template directories at `monitor/tests.py:24`. | Modify | Yes |

![Baseline dependency graph: references and verified framework relationships](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman/docs/impact-analysis/23103329/graphs/baseline-dependencies.png)

![Impact graph: two SIS locations, level-1 consumers and the level-2 alternative template](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman/docs/impact-analysis/23103329/graphs/ripple-impact.png)

The baseline graph uses **caller/referrer -> dependency**. The ripple graph uses **changed surface -> potentially affected consumer**. Labels distinguish static syntax from manually verified configuration/data flow; dashed links represent proposed outcome-flag behavior. The graph sources are committed alongside the images.

## B4. Check the estimate

**Hand trace to level 2:** baseline `monitor/views.py:36` returns a redirect for `monitor-subscribe-done`. `monitor/urls.py:4,8` consumes the exported subscription handler, and line 9 binds the done route to `direct_to_template` with the identifier `monitor/subscribe_done.html`. Django resolves that identifier through the loaders in `settings_default.py:58-60`. In the isolated monitor tests, `monitor/tests.py:24` clears `TEMPLATE_DIRS`, so the app-directory copy becomes the selected confirmation file. This verifies `S1 -> C1 -> C3`; it crosses a browser redirect and framework template lookup, rather than one direct Python call. In normal operation the root template directory at settings lines 82-84 takes precedence.

**Likely false positive for modification:** `monitor/urls.py` is in the CIS because it imports the view and owns the redirect destination. Inspection shows that the existing route can remain unchanged when the warning is selected by a query flag. The later diff confirms this prediction: it belongs in FPIS for changed-file accounting, while remaining a retest target.

**Possible missing dependency / potential DIS:** a pure Python AST pass cannot resolve the string-selected app-local confirmation template or prove that the template’s `request` variable exists. Manual inspection adds the alternate template to the CIS before comparison and checks `settings_default.py:77` for the request context processor. It is a potential blind spot, **not an actual DIS**. The final DIS is empty. Neither finding warrants pretending a new Python call edge exists.

## B5. Effort, risk and tool reflection

**Change size estimate:** 4 technical files to modify (view, two templates, tests), plus 2 documentation files: **6 modifications**. Retest 7 unchanged context files: route configuration, `monitor/forms.py`, `monitor/models.py`, `settings_default.py`, `templates/base.html`, `monitor/templates/monitor/subscribe_email.txt`, and the production subscription form. These counts overlap at workflow level, so they are file counts, not numbers of independent test cases.

**Risk: medium.** The patch is small and has no schema migration, but it combines persistent state, an unreliable external service, an HTTP redirect and two template-loading paths. A wrong message can invite repeat subscriptions; an overly broad exception catch can hide unrelated faults. Preserve save-before-delivery ordering, catch the intended SMTP/connection failures, treat zero messages as failure, and keep the warning flag display-only. Configuring an email server, automatic retries, duplicate prevention and daily-alert behavior are outside this CR.

| Activity | Estimated student effort |
| --- | --- |
| Read baseline and reproduce failure | 0.75 h |
| Trace dependencies and check template configuration | 0.75 h |
| Implement the scoped view/template repair | 0.75 h |
| Add and run regression tests | 1.25 h |
| Browser and saved-record checks | 0.50 h |
| Update user/developer documentation | 0.50 h |
| Review and prepare the change PR | 0.50 h |
| **Total** | **5.00 h** |

This is a retrospective judgment estimate for a student familiar with the supplied environment, not a measured prediction or a claim about actual time spent. It excludes initial legacy-runtime setup and lecturer response time.

| Tool / technique | Strength for this CR | Limitation for this CR |
| --- | --- | --- |
| Python 2.7 AST extractor | Reproducible syntax inventory of the actual legacy snapshot without executing it; captures call/route/template-name clues. | Does not resolve wildcard imports, ORM dispatch, decorators or template loaders. Its manually selected strings are not exhaustive; the custom tool itself needs review. |
| Git history and blame | Locates the handler’s origin and shows earlier view/route/template co-changes. | Older broad refactors can overstate coupling; missing history cannot prove independence or causation. |
| AI assistant | Helps propose candidate components, explain relationships and check coverage against the brief. | Can invent edges or overstate confidence. All suggestions and the AI-assisted extractor are disclosed; source verification and student understanding are still required. |

## Retrospective implementation comparison and verification

The reconstructed candidates were recorded in analysis commit `f4e9dfc` before this workflow created the comparison artifact; prior implementation knowledge is disclosed above. The [implementation diff](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/implementation-diff.txt) compares only `3d58b30..2e8139e`. It shows 4 technical files plus 2 documentation files changed, 1 technical candidate unmodified and no technical DIS. No other fix PR is included.

The existing PR #11 [hosted Docker run](https://github.com/yy-y22/malaysiacrime/actions/runs/47122846846) records **78 tests, OK** for `2e8139e`: 73 existing tests plus 5 new regression tests. The [preserved log](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/pr11-hosted-tests.log) is implementation verification performed earlier, not evidence that this impact analysis preceded implementation. The [before-fix log](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/pr11-regression-before.log) records the missing-`smtplib` failure and unsuccessful warning/zero-send assertions.

| Scenario | Expected implemented behavior | Evidence |
| --- | --- | --- |
| SMTP failure | One saved subscription, warning redirect, no error page. | PR #11 regression and browser evidence. |
| Connection failure | Same saved-record and warning behavior. | `SubscriptionEmailFailureTestCase.test_connection_failure_preserves_subscription`. |
| Zero messages sent | Warning, while retaining the record. | `test_zero_emails_sent_shows_warning`. |
| Successful delivery | One saved subscription and normal confirmation. | `test_success_shows_confirmation_without_warning`. |
| Invalid email | No save and no subscriber email. | `test_invalid_email_does_not_save_or_send`. |
| Both template-loader paths | Same correct outcome message. | Failure helper checks production and app-local templates. |
| Refresh the done page | Read-only GET does not create a record. | Existing route is generic template rendering; preserved browser workflow and source check. |

The analysis-only branch also passed a fresh run of the existing **73 baseline tests**; see [its local test log](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/analysis-branch-tests.log). This verifies that this branch still contains the baseline application, not PR #11’s five added tests. The [analysis validator](https://github.com/yy-y22/malaysiacrime/blob/assignment_osman/docs/impact-analysis/23103329/evidence/validation.txt) checks source excerpts, set arithmetic, links, image integrity and the analysis-only change boundary.

The earlier browser checks used a temporary database and an in-memory email backend; no real email was sent. Screenshots below are preserved from that implementation check, not newly created pre-change evidence.

![Earlier PR #11 browser check: saved subscription with email-failure warning](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman/docs/impact-analysis/23103329/evidence/pr11-subscription-failure.png)

![Earlier PR #11 browser check: successful confirmation](https://raw.githubusercontent.com/yy-y22/malaysiacrime/assignment_osman/docs/impact-analysis/23103329/evidence/pr11-subscription-success.png)

## Eligibility, student review and submission checklist

- [x] Correct group fork and fixed snapshots recorded.
- [x] Branch named `assignment_osman`; matric folder `23103329`.
- [x] Osman confirmed exclusive group ownership of this CR in the chat.
- [x] A1-A4 and B1-B5 drafted with source evidence, two techniques, graphs and AI disclosure.
- [ ] Lecturer explicitly accepts retrospective use; record the reply before submission.
- [ ] Osman reviews the report, checks terminology against Chapter 6 and can explain the hand trace and sets.
- [ ] Open the analysis-only assignment PR against `master` with this full report as its description.
- [ ] Add `suhadaudd11` as reviewer or assignee and verify the request succeeded before **11 December 2026, 11:59 PM (Malaysia time)**.
- [ ] Verify evidence-image links on the published PR.

If retrospective use is rejected, do not submit this CR as a compliant pre-implementation assignment. Preserve the work and choose an untouched CR. No PR merge or deployment is part of this submission.
