#!/usr/bin/env python3
"""Run the evidence commands, save verbatim logs, and build a read-only viewer.

The HTML pages are an optional read-only viewer. Submitted screenshots display
the saved command-output files on GitHub. This does not manufacture terminal
screenshots or claim that Django tests were run.
"""
from datetime import datetime, timezone
import html
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VIEW = Path('/private/tmp/wif3005-pr17-evidence-viewer')
VIEW.mkdir(exist_ok=True)
titles = {'static': 'Python AST static inspection', 'history': 'Git co-change history',
          'templates': 'Template and configuration reference search'}
runs = []
for mode, title in titles.items():
    relative = 'docs/impact-analysis/23097581/inspect_dependencies.py'
    command = [sys.executable, relative, '--mode', mode]
    started = datetime.now(timezone.utc).isoformat(timespec='seconds')
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    (HERE / (mode + '-output.txt')).write_text(result.stdout)
    (HERE / (mode + '-stderr.txt')).write_text(result.stderr)
    runs.append({'mode': mode, 'command': command, 'started_utc': started,
                 'exit_code': result.returncode})
    page = '''<!doctype html><html lang="en"><meta charset="utf-8">
<title>Evidence: TITLE</title><style>
body{font-family:system-ui;margin:28px;color:#18202b;background:#fafbfc}
h1{font-size:25px;margin:0 0 8px}p{margin:6px 0;font-size:14px}
nav{margin-bottom:16px}nav a{margin-right:20px;color:#174c85}
.meta{background:#edf2f7;padding:12px 16px;border:1px solid #cbd5e1}
code{font-size:13px;overflow-wrap:anywhere}
pre{background:white;border:1px solid #cbd5e1;padding:16px;font:15px/1.4 Menlo,monospace;
white-space:pre-wrap;overflow-wrap:anywhere;margin-top:12px}
</style><nav><a href="static.html">AST inspection</a><a href="history.html">Git history</a>
<a href="templates.html">Template references</a><a href="graph.html">Impact graph</a></nav>
<h1>TITLE</h1><p>Read-only evidence viewer — WIF3005, PR #17, 23097581</p>
<div class="meta"><p>Captured command: <code>COMMAND</code></p>
<p>Execution started: TIME · Exit code: EXIT</p>
<p>Actual captured stdout below. Browser screenshot; not a native terminal screenshot.</p></div>
<pre>STDOUT</pre>STDERR</html>'''
    page = page.replace('TITLE', html.escape(title)).replace('COMMAND', html.escape(' '.join(command)))
    page = page.replace('TIME', html.escape(started)).replace('EXIT', str(result.returncode))
    page = page.replace('STDOUT', html.escape(result.stdout))
    page = page.replace('STDERR', '<pre>' + html.escape(result.stderr) + '</pre>' if result.stderr else '')
    (VIEW / (mode + '.html')).write_text(page)
    if result.returncode:
        raise SystemExit(f'{mode} failed: {result.stderr}')
(HERE / 'run-manifest.json').write_text(json.dumps(runs, indent=2) + '\n')

# One stable identifier per CIS table row, including C0 (the SIS).
nodes = [
    ('C0', 0, 35, 552, 350, 160, ['crime/forms.py', 'CrimeCreateForm.lat/lng', 'CrimeUpdateForm.lat/lng', 'SIS: proposed range checks']),
    ('C1', 1, 515, 110, 390, 130, ['crime/views.py', 'create() and update()', 'Call / validation before save']),
    ('C2', 1, 515, 400, 390, 130, ['templates/crime/', 'create.html, update.html', 'Hidden inputs and error display']),
    ('C3', 1, 515, 690, 390, 130, ['crime/templates/crime/', 'create.html, update.html', 'Alternate app-local templates']),
    ('C4', 1, 515, 980, 390, 130, ['crime/models.py', 'Crime.lat/lng and save()', 'Shared stored coordinate data']),
    ('C5', 2, 1085, 60, 550, 125, ['crime/urls.py, root urls.py', 'Public create/update routing']),
    ('C6', 2, 1085, 250, 550, 125, ['crime/tests/', 'create_tests.py, update_tests.py', 'POST regression checks']),
    ('C7', 2, 1085, 440, 550, 125, ['settings_default.py', 'TEMPLATE_LOADERS and TEMPLATE_DIRS']),
    ('C8', 2, 1085, 630, 550, 190, ['templates/crime/show.html', 'templates/main/index.html', 'templates/main/recent_commented.html', 'templates/main/recent_updated.html', 'Stored coordinates used by map pages']),
    ('C9', 2, 1085, 885, 550, 125, ['feeds/feeders.py', 'item_geometry(): (lng, lat)']),
    ('C10', 2, 1085, 1075, 550, 125, ['crime/admin.py: CrimeAdmin', 'Shared model; no public-form dependency', 'Likely false positive: retest/check only'])]
edges = [('C0', 'C1'), ('C0', 'C2'), ('C0', 'C3'), ('C0', 'C4'),
         ('C1', 'C5'), ('C1', 'C6'), ('C2', 'C7'), ('C3', 'C7'),
         ('C4', 'C8'), ('C4', 'C9'), ('C4', 'C10')]
(HERE / 'cis-graph.json').write_text(json.dumps({'nodes': [{'id': n[0], 'level': n[1], 'labels': n[6]} for n in nodes],
                                               'edges': edges}, indent=2) + '\n')
out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1680" height="1350" viewBox="0 0 1680 1350">',
       '<rect width="1680" height="1350" fill="white"/>',
       '<defs><marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#64748b"/></marker></defs>',
       '<g font-family="Arial, sans-serif" fill="#15263d">',
       '<text x="35" y="35" font-size="25" font-weight="bold">Coordinate-validation impact analysis: every CIS row and its ripple level</text>',
       '<text x="35" y="68" font-size="18">Arrows trace candidate impact relationships, not program execution or call direction.</text>']
byid = {n[0]: n for n in nodes}
for a, b in edges:
    na, nb = byid[a], byid[b]
    x1, y1 = na[2] + na[4], na[3] + na[5] / 2
    x2, y2 = nb[2], nb[3] + nb[5] / 2
    dash = ' stroke-dasharray="8 6"' if b == 'C10' else ''
    out.append(f'<path d="M{x1},{y1} C{x1+80},{y1} {x2-80},{y2} {x2},{y2}" fill="none" stroke="#64748b" stroke-width="2"{dash} marker-end="url(#arrow)"/>')
for ident, level, x, y, w, h, labels in nodes:
    dash = ' stroke-dasharray="8 6"' if ident == 'C10' else ''
    fill = '#e8f1fc' if level == 0 else '#f7faff'
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="#31557d" stroke-width="2"{dash}/>')
    out.append(f'<text x="{x+16}" y="{y+28}" font-size="20" font-weight="bold">{ident} — Level {level}</text>')
    for j, line in enumerate(labels):
        out.append(f'<text x="{x+16}" y="{y+57+j*25}" font-size="18">{html.escape(line)}</text>')
out += ['<text x="35" y="1260" font-size="18">C0–C10 match the report table one-to-one. Dashed C10 = likely false positive, not confirmed FPIS.</text>',
        '<text x="35" y="1292" font-size="18">The duplicate app-local templates are C3 in the CIS. No current CIS row is labelled DIS.</text>',
        '<text x="35" y="1324" font-size="18">AIS, FPIS and DIS require post-implementation evidence; the CR has not been implemented in this assignment.</text>', '</g></svg>']
svg = '\n'.join(out)
(HERE / 'ripple-graph.svg').write_text(svg)
(VIEW / 'ripple-graph.svg').write_text(svg)
(VIEW / 'graph.html').write_text('<!doctype html><html><meta charset="utf-8"><title>CIS graph</title><style>body{margin:0;background:white}img{display:block;width:100%;height:auto}</style><img src="ripple-graph.svg" alt="CIS graph C0 to C10"></html>')
print('All three commands completed successfully; logs and read-only viewer generated.')
print('Viewer: ' + str(VIEW))
