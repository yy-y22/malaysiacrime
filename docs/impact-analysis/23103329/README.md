# Osman 23103329 - subscription impact analysis

**Status: retrospective draft; lecturer eligibility and student review pending.** Group ownership is confirmed. No assignment submission PR has been opened, and no lecturer review request has been sent.

Start with [the full report](report.md) or [the rendered local preview](report-preview.html), which covers A1-A4 and B1-B5. [submission-pr-body.md](submission-pr-body.md) is the prepared GitHub description, with branch-qualified evidence links. It must only be used after eligibility is confirmed.

- [Chronology and eligibility](chronology.md): actual order of work and outstanding gates.
- [Lecturer clarification draft](lecturer-clarification-draft.md): ready-to-send wording; not sent by the assistant.
- [Student review checklist](student-review.md): personal verification steps for Osman.
- [AI prompts and verification](ai-use.md), with [the supplied task prompt](task-prompt.md).
- [Baseline candidates](baseline-candidates.json) and [set comparison](evidence/impact-set-comparison.json).
- [Static output](evidence/static-analysis.txt) / [JSON](evidence/static-analysis.json), [history](evidence/version-history.txt), and [implementation diff](evidence/implementation-diff.txt).
- `graphs/`: editable SVG, PNG screenshots, and machine-readable ripple data.

## Reproduce the analysis

Run from the repository root with complete Git history and Python 2.7 available:

```bash
python2 docs/impact-analysis/23103329/tools/static_analysis.py
python2 docs/impact-analysis/23103329/tools/static_analysis.py --json
python3 docs/impact-analysis/23103329/tools/render_evidence.py
python2 docs/impact-analysis/23103329/tools/render_report.py
python3 docs/impact-analysis/23103329/tools/validate_analysis.py
```

The static tool reads snapshot `3d58b30` using `git show`; it does not inspect the current application files or execute the application. Expected result: **43 Python files, zero parse errors**. The comparison uses implementation `2e8139e`; expected technical counts are **SIS 2, CIS 5, AIS 4, FPIS 1, DIS 0**, with 2 documentation files counted separately.

The supplied environment used an existing PyPy Python 2.7.18 runtime, without changing application packages. The Python 3 evidence renderer uses only the standard library; the report preview uses the already-required Markdown package with Python 2.7. It creates HTML/SVG; PNGs are browser screenshots of those renderings. Output screenshots are labelled as rendered transcripts, not as a separate terminal session. Raw output remains available for inspection.

Source snapshots in `evidence/baseline__*.txt` and `implemented__*.txt` are line-numbered extracts with trailing whitespace normalized for readability; the pinned Git objects are authoritative. PR11 `.log` copies normalize trailing whitespace for display; their commands, timestamps and results are preserved. The log and browser PNG files are earlier implementation evidence, not evidence of an independently timed impact analysis.

## Next step

Obtain the lecturer reply and complete student review. If accepted, update the pending statuses, open one analysis-only PR from `assignment_osman` into `master` with the prepared full description, request `suhadaudd11`, and verify the request before the deadline. If rejected, stop this CR and choose an untouched one. Do not merge any PR.
