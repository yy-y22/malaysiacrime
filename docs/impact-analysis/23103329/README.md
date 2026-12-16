# Pause/resume impact analysis — actual prompt-sequence rerun

Completed locally from baseline `3d58b3077520bdec4b0a13905119274adba012d1` on `assignment_osman_mohammedelamin`. Previous drafts/history are preserved in their original branches/worktrees. No feature, schema or migration implementation. The student-approved report is submitted in [PR #29](https://github.com/yy-y22/malaysiacrime/pull/29) against `master`, with `suhadaudd11` requested as reviewer; it remains unmerged. Rendering and evidence links were verified on 16 December 2026.

## Read the results
- [Actual prompt log](prompt-log.md), with the exact six prompts inline and links to responses/metadata.
- [Prompt-log preview](prompt-log-preview.html), for reading/copying the actual prompts.
- [Corrected report](report.md) and [rendered report](report-preview.html).
- [Current full PR body](submission-pr-body.md), with published branch-hosted evidence links.
- [Structured candidate table](candidate-data.json), [graph edges](graphs/graph-data.json), and [validation output](evidence/validation.txt).

## Actual runs
1. Scope and overlap — prompts/01-scope.txt.
2. Dependency analysis and evidence — prompts/02-dependencies.txt.
3. Complete report draft — prompts/03-report.txt.
4. Source/rubric review — prompts/04-review.txt.
5. Corrected report — prompts/05-corrected-report.txt.
6. Narrow arithmetic/caption correction — prompts/06-final-arithmetic.txt.

The six completed executions are logged with input/output hashes, response files and metadata. The first stage3 attempt was interrupted with no completed response; its recorded retry is disclosed in the prompt log. No response was retroactively edited to hide errors. The original report was stage5 plus the exact-match replacements returned by stage6. The current report also applies the separately recorded [editorial amendment](editorial-amendments.json), authorized on 16 December 2026 to clarify the boundary with Anas’s admin-approval CR and shared sender integration risk. The later submission/rendering correction is recorded in the same amendment file. These chat edits are not additional CLI prompt runs. Raw response Markdown is archived unchanged; root-relative links are intended for the final report location.

## Scope and findings
CR: pause/resume daily crime alerts while retaining subscription/UUID/email/area, existing info endpoint, explicit CSRF-protected POST, read-only GET, idempotent desired states, active defaults, ordinary recipient selection and no special catch-up send. Unsubscribe stays unchanged. Search belongs to Gading and is excluded; other roster CRs/prior closed fixes/modernization are excluded. The user authorized selection based on no identified roster overlap; teammate confirmation is not invented.

Three SIS behavior owners expand to 24 component rows and 21 unique files. Forecast:7 existing files to edit,3 proposed migration-package files and11 other files to retest. Component action rows are11 modify/create and13 retest-only; these are NOT file counts. AIS/FPIS/DIS remain unknown. The conditional false-positive example is a possibly redundant dedicated requirements.txt check, not an unchanged route already correctly predicted retest-only.

The baseline graph shows focused consumer-to-provider paths. The outward graph uses changed-surface-to-consumer direction and shows all candidate IDs (some grouped), including the genuine level2 info-handler -> monitor routes -> root include chain. Direct model persistence makes subscribe() level1, despite a longer path through the form. Provider checks and proposed files have no invented baseline ripple levels.

## Evidence and reproduction
The assistant captured fresh AST inventory over43 Python files, Git history/blame/tree output,18 byte-exact source extracts and exact-version Django1.3.1 form-generation source metadata. Command provenance is in evidence/command-manifest.json. The inherited analyzer was reused unchanged from8bf8e52; it inventories syntax, not resolved runtime dependencies. Raw outputs are preserved. Evidence PNGs are screenshots of faithful displays of real captured output, not interactive terminal captures or simulated results. Assistant checks are not personal student verification.

The model calls use read-only Codex CLI. tools/run_prompt.py can execute a named input; do not rerun it on top of the preserved logs without backing them up. tools/build_prompt_log.py checks execution hashes and builds the log. tools/render_graphs.py and prepare_evidence.py generate source-backed diagram/output HTML; gstack browse captures PNGs. tools/render_report.py uses Markdown3.7 installed outside the repo at ~/.gstack/tooling/osman-report. tools/validate_rerun.py checks source/provenance/counts/links and analysis-only scope. No application dependency was added.

The final package omits a separate declaration section. Factual prompt/tool provenance and rubric-required AI-suggested markers remain. The student confirmed on 16 December 2026 that they checked, reviewed and approved everything, including the AI-use log; PR #29 is submitted and review was requested from `suhadaudd11`. Lecturer review and feature implementation remain outstanding. The recorded assignment deadline is11December2026,23:59Malaysia time.
