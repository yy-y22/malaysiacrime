#!/usr/bin/env python3
"""Check source provenance, set arithmetic, local links and analysis-only scope."""
from pathlib import Path
import json
import re
import struct
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
REPO = Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip())
BASE = '3d58b3077520bdec4b0a13905119274adba012d1'
HEAD = '2e8139e4a7ca6acc3f11025595888754b0a5ce62'
PREFIX = 'docs/impact-analysis/23103329/'


def git(*args):
    return subprocess.check_output(['git'] + list(args), cwd=str(REPO), text=True)


def main():
    candidates = json.loads((ROOT / 'baseline-candidates.json').read_text())
    frozen = json.loads(git('show', 'f4e9dfc:' + PREFIX + 'baseline-candidates.json'))
    assert candidates == frozen, 'Candidate record changed after the freeze commit'
    cis = {row['component'] for row in candidates['CIS']}
    sis = set(candidates['SIS'])
    changed = set(git('diff', '--name-only', BASE, HEAD).splitlines())
    docs = {'README.md', 'docs/ARCHITECTURE.md'}
    technical = changed - docs
    comparison = json.loads((ROOT / 'evidence/impact-set-comparison.json').read_text())
    assert sis <= cis and (len(sis), len(cis), len(technical)) == (2, 5, 4)
    assert set(comparison['AIS_technical']) == technical
    assert set(comparison['FPIS_modification_scope']) == cis - technical == {'monitor/urls.py'}
    assert set(comparison['DIS']) == technical - cis == set()
    assert len(changed) == 6 and set(comparison['documentation_changed']) == docs
    assert all(row['ai_suggested'] for row in candidates['CIS'])
    print('PASS: frozen candidates and 2/5/4/1/0 set accounting; 2 documentation changes')

    inventory = json.loads((ROOT / 'evidence/static-analysis.json').read_text())
    python_files = {path for path in git('ls-tree', '-r', '--name-only', BASE).splitlines() if path.endswith('.py')}
    assert set(inventory['files']) == python_files and len(python_files) == 43
    view_rows = inventory['files']['monitor/views.py']
    calls = {(row['line'], row['value']) for row in view_rows if row['kind'] == 'call_syntax'}
    assert {(23, 'form.save'), (25, 'moniton.save'), (29, 'send_mail'), (36, 'redirect')} <= calls
    assert any(row['kind'] == 'except_syntax' and row['value'] == 'smtplib.SMTPException' and row['line'] == 33 for row in view_rows)
    assert not any(row['kind'] in ('import', 'from_import') and row['value'].startswith('smtplib') for row in view_rows)
    for path, rows in inventory['files'].items():
        lines = git('show', BASE + ':' + path).splitlines()
        assert all(1 <= row['line'] <= len(lines) for row in rows)
    print('PASS: 43-file AST inventory, source line ranges and independently checked focal syntax')

    excerpt_count = 0
    for path in (ROOT / 'evidence').glob('*.txt'):
        text = path.read_text()
        if not text.startswith('Snapshot: '):
            continue
        lines = text.splitlines()
        revision = lines[0].split(': ', 1)[1]
        source_path = lines[1].split(': ', 1)[1]
        original = git('show', revision + ':' + source_path).splitlines()
        extracted = lines[3:]
        assert len(original) == len(extracted), path.name
        for number, (raw, actual) in enumerate(zip(original, extracted), 1):
            assert actual == ('%4d | %s' % (number, raw)).rstrip(), (path.name, number)
        excerpt_count += 1
    print('PASS: %s line-numbered source extracts match pinned Git objects' % excerpt_count)

    report = (ROOT / 'report.md').read_text()
    for section in ('A1', 'A2', 'A3', 'A4', 'B1', 'B2', 'B3', 'B4', 'B5'):
        assert len(re.findall(r'^## ' + section + r'\.', report, flags=re.M)) == 1
    for md in ROOT.glob('*.md'):
        for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', md.read_text()):
            if re.match(r'https?://|mailto:', target) or target.startswith('#'):
                continue
            assert (md.parent / target.split('#')[0]).exists(), (md.name, target)
    for revision, path, line in re.findall(r'/blob/([a-f0-9]{40})/([^\s)#]+)#L(\d+)', report):
        assert 1 <= int(line) <= len(git('show', revision + ':' + path).splitlines())
    for image in list((ROOT / 'graphs').glob('*.png')) + list((ROOT / 'evidence').glob('*.png')):
        data = image.read_bytes()
        assert data[:8] == b'\x89PNG\r\n\x1a\n'
        width, height = struct.unpack('>II', data[16:24])
        assert width >= 600 and height >= 250, image.name
    for svg in (ROOT / 'graphs').glob('*.svg'):
        ET.parse(str(svg))
    ripple = json.loads((ROOT / 'graphs/ripple-data.json').read_text())
    assert {node['component'] for node in ripple['nodes']} == cis
    nodes = {node['id']: node for node in ripple['nodes']}
    assert nodes['C3']['level'] == nodes['C1']['level'] + 1 == 2
    assert {(edge['from'], edge['to']) for edge in ripple['edges']} >= {('S1', 'C1'), ('C1', 'C3')}
    print('PASS: nine rubric headings, local links, pinned source links, PNG/SVG integrity and graph/table agreement')

    log = (ROOT / 'evidence/pr11-hosted-tests.log').read_text()
    assert 'Ran 78 tests' in log and re.search(r'\bOK\s*$', log, flags=re.M)
    assert '2e8139e' in log, 'Hosted log does not identify implementation commit'
    assert 'retrospective' in report.lower() and 'lecturer acceptance' in report.lower()
    ai = (ROOT / 'ai-use.md').read_text()
    assert 'student' in ai.lower() and (ROOT / 'task-prompt.md').exists()
    tracked = git('diff', '--name-only', BASE).splitlines()
    untracked = git('ls-files', '--others', '--exclude-standard').splitlines()
    assert all(path.startswith(PREFIX) for path in tracked + untracked), 'Changes outside analysis folder'
    print('PASS: preserved 78-test provenance, disclosure and analysis-only change boundary')
    print('PENDING: lecturer eligibility, personal student review, assignment PR and lecturer assignment')


if __name__ == '__main__':
    main()
