# AI assistance and verification record

## Actual task prompts

1. User: "i want you to make a plan to get that done" (after supplying the WIF3005 impact-analysis brief).
2. During clarification, user selected "My assignment: PR #11 (Recommended)" and supplied matric **23103329**.
3. User: "PLEASE IMPLEMENT THIS PLAN:" followed by the plan to prepare one retrospective impact analysis for PR #11, use fixed snapshots 3d58b30/2e8139e, run Python 2.7 AST static analysis and Git history analysis, disclose prior knowledge and AI assistance, answer A1-A4/B1-B5, commit evidence, and gate submission on lecturer eligibility.
4. User confirmed exclusive group ownership; lecturer retrospective acceptance was reported as "No reply or permission yet".

The full implementation-plan prompt is reproduced in `task-prompt.md`.

## Assistant-written interpretation of the task

"Analyse the baseline snapshot 3d58b30 of yy-y22/malaysiacrime for the CR 'Preserve subscriptions when confirmation email fails'. Identify SIS and candidate dependencies with file/line evidence; use deterministic Python 2.7 AST extraction and Git history as separate non-AI techniques. Distinguish syntax from resolved calls, manual framework/template tracing, regression-only providers and documentation obligations. Mark every AI-suggested CIS entry, disclose that PR11 was already implemented/known, and do not invent DIS or pre-implementation chronology. Compare with 2e8139e only in a labelled retrospective section. Do not change application code, existing PRs or merge anything."

This paragraph is an assistant-written consolidation of the supplied plan, not a second user prompt or a separate model execution. The actual user task prompt is preserved separately. No subagent produced the candidate sets. A separate AI subagent later reviewed the draft for source accuracy, set accounting and rubric gaps; that review is additional AI assistance, not a third non-AI technique.

## Verification ledger

| AI suggestion | Source/tool check performed by assistant | Remaining student check |
| --- | --- | --- |
| `subscribe()` is a direct target. | Baseline AST call syntax and source lines 20-36; save-before-mail ordering and imports read manually. | Re-open pinned source and explain failure handler. |
| Production confirmation text must change. | Baseline template line 7 and filesystem loader configuration. | Explain why unconditional success text is inaccurate. |
| URL configuration is a candidate, not a required source edit. | Wildcard import, callable binding and named done-template route at lines 4,8,9; later diff has no URL change. | Explain FPIS versus retest requirement. |
| Tests depend on the changed behavior. | Baseline `MonitonTestCase.test_post_subscribe` and later regression tests; preserved hosted log. | Explain each failure/success assertion. |
| App-local template is a level-2 configuration impact. | Route template name, app-directory loader and tests clearing TEMPLATE_DIRS. | Manually trace the template selection. |
| No technical DIS is required. | Set difference computed from frozen candidates and fixed implementation diff. | Check the selected file-level counting convention against lecture definitions. |

The custom AST extractor and report text were AI-assisted. Its output is deterministic but still requires checking. AI source verification is not represented as personal verification by Osman; `student-review.md` remains unchecked.
