# Actual user implementation prompt

The following is the user’s supplied plan, copied for AI-use disclosure. It is a task instruction record, not a claim that the eligibility gates have been satisfied.

PLEASE IMPLEMENT THIS PLAN:
# Complete Osman’s impact-analysis assignment using PR #11

## Goal and submission

Prepare one individual analysis of **“Preserve subscriptions when confirmation email fails”**, using matric number **23103329**.

The submission will be an analysis-only PR from `assignment_osman` into the group fork’s `master`. Its description will contain **A1–A4 and B1–B5**; graphs, screenshots and supporting output will be committed under `docs/impact-analysis/23103329/`.

Existing PRs #11–#15 remain unchanged and unmerged. This follows the submission structure in the assignment brief. [The user’s source citation points to WIF3005_Assignment_Impact_Analysis.pdf.]

## 1. Resolve eligibility before submission

- Confirm with teammates that Osman owns the email-failure CR and nobody else is analysing it.
- Seek lecturer clarification about using this CR, because its implementation already exists. Explain the actual chronology.
- Preparation may continue as a clearly labelled **retrospective analysis**, but do not present it as analysis completed before implementation.
- If retrospective use is rejected, stop this submission and select an untouched CR before continuing.

## 2. Establish an evidence baseline

Use two fixed snapshots:

- **Before:** `3d58b30`, the base of PR #11.
- **Implemented change:** `2e8139e`, PR #11’s implementation.

First analyse the baseline, recording candidate impacts without consulting the implementation diff. Then compare the estimate with the implementation. Explicitly disclose that the implementation was already known; this separation does not recreate an independent historical prediction.

Use two non-AI analysis techniques:

1. **Static analysis:** a deterministic analyzer using the existing Python 2.7 `ast` library to extract imports, definitions, calls and relevant string references. Record its commands, source and limitations.
2. **Version-history analysis:** `git log` and `git blame` to investigate changes involving subscription handling and confirmation templates. Report absent co-change evidence honestly.

Save genuine tool output and readable screenshots. Preserve the AI prompts used, mark AI-suggested CIS entries, and verify every entry against source code. No package upgrade is needed.

## 3. Write the marked report

| Task | Required content for this CR |
|---|---|
| A1 | Define the saved-subscription/email-failure behavior and justify a corrective classification; link PR #11. |
| A2 | Place impact analysis in the analysis phase of IEEE 1219, explaining inputs and the decision to accept and scope this CR. |
| A3 | Define SIS, CIS, AIS, FPIS and DIS, with concrete examples; distinguish estimated impacts from retrospectively observed changes. |
| A4 | Explain why dependency analysis is the main approach, supported by available documentation and traceability. |
| B1 | Identify direct change targets from baseline evidence, starting with subscription handling and confirmation output. |
| B2 | Explain both analysis techniques, their actual output and screenshots. |
| B3 | Build the required CIS table: component, dependency type, ripple level, discovery method and modify/retest action. Mark AI suggestions explicitly. |
| B4 | Manually verify one genuine level-2 impact path. Investigate a likely false positive and a possible missed dynamic/template dependency. |
| B5 | Count components to modify and retest, estimate effort by activity, justify the risk rating, and explain each tool’s strengths and limitations. |

Create two labelled graphs: the relevant baseline dependencies and the outward impact propagation. Define arrow direction and distinguish observed dependencies from proposed behavior.

Use the implementation diff only in a separate retrospective comparison. Include documentation, tests and both template copies in the accounting where supported; do not manufacture a discovered impact merely to populate a set.

## 4. Validate and publish

Before opening the submission PR:

- Verify every cited symbol, path and line against its stated snapshot.
- Check graph edges and ripple levels against the CIS table.
- Ensure all nine task headings are complete and evidence images render.
- Confirm the branch contains only analysis artifacts, with no application, schema or dependency changes.
- Reference the existing **78-test** PR #11 result accurately as implementation verification, not evidence of pre-implementation analysis.
- Commit and push the analysis branch; open a clearly titled impact-analysis PR against `master`.
- Add **`suhadaudd11` as reviewer or assignee** and verify the assignment succeeded before **11 December 2026, 11:59 PM**.
- Leave the submission and all implementation PRs unmerged.

## Completion criteria

The work is complete when eligibility is resolved, Osman has verified and can explain the analysis, the evidence is committed under his matric number, and the open submission PR contains the full report with the lecturer assigned. Save a handoff containing the submission URL, commit, checks and any lecturer feedback.
