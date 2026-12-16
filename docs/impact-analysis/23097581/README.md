# PR #17 impact-analysis evidence

This directory records analysis of the legacy baseline
`3d58b3077520bdec4b0a13905119274adba012d1`, not the separate `modernise` work.

The revision responds to the review dated 11 December 2026. The new evidence was
captured on 16 December 2026 Malaysia time, after the original assignment deadline.
It does not replace the original submission/feedback history.

## Reproduce the source checks

Run from a Git checkout that contains the baseline commit:

```sh
python3 docs/impact-analysis/23097581/inspect_dependencies.py --mode static
python3 docs/impact-analysis/23097581/inspect_dependencies.py --mode history
python3 docs/impact-analysis/23097581/inspect_dependencies.py --mode templates
```

`static-output.txt`, `history-output.txt`, and `templates-output.txt` contain the
captured standard output. `run-manifest.json` records the command, UTC start time,
and exit code. Each command exited 0; stderr was empty for all three commands.
The template-search mode removes the repeated baseline-SHA prefix from the Git
grep output to make the paths readable; it does not change the source matches.

The three JPEG screenshots show these captured-output files in the browser
from raw.githubusercontent.com. They are browser screenshots of recorded output, not native terminal or
IDE screenshots. The full text logs and executable script are included so the
results can be checked without relying on the pictures.

These checks read source and Git history. They do not import Django, run the
application, implement the proposed coordinate-validation change, or demonstrate
the outcome of runtime acceptance tests.

## CIS graph

`cis-graph.json` records one node per CIS row (C0 through C10), its level, and the
analysis edges. `ripple-graph.svg` is the vector diagram displayed in the report. `build_revision_evidence.py` regenerates the logs and SVG.

The app-local templates are already in C3 of the CIS, so they are not DIS.
No AIS, FPIS, or DIS is claimed as confirmed before implementation. C10 is only a
likely false-positive candidate. B4 of the PR describes a possible future omission
outside the CIS and states how it would be checked.
