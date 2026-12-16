"""Check actual prompt provenance, pinned evidence and analysis-only scope."""
from pathlib import Path
import subprocess,json,hashlib,re,struct,xml.etree.ElementTree as ET
r=Path(__file__).resolve().parents[1];repo=r.parents[2]
def git(*args):return subprocess.check_output(['git']+list(args),cwd=repo)
base='3d58b3077520bdec4b0a13905119274adba012d1';checks=[]
for name in ['01-scope','02-dependencies','03-report','04-review','05-corrected-report','06-final-arithmetic']:
 p=r/'prompts'/(name+'.txt');out=r/'responses'/(name+'.md');meta=json.loads((r/'responses'/(name+'.execution.json')).read_text())
 assert meta['exit_code']==0 and out.stat().st_size>0,name
 assert hashlib.sha256(p.read_bytes()).hexdigest()==meta['prompt_sha256'],name
 assert hashlib.sha256(out.read_bytes()).hexdigest()==meta['response_sha256'],name
checks.append('Six actual prompt/response pairs have successful executions and matching input/output hashes.')
m=json.loads((r/'evidence/command-manifest.json').read_text());assert m['baseline']==base
for path in m['source_paths']:assert (r/'evidence'/('baseline__'+path.replace('/','__')+'.txt')).read_bytes()==git('show',base+':'+path)
assert len(m['source_paths'])==18
inv=json.loads((r/'evidence/static-inventory.json').read_text());assert inv['snapshot']==base and inv['python']=='2.7.18'
assert set(inv['files'])=={p for p in git('ls-tree','-r','--name-only',base).decode().splitlines() if p.endswith('.py')}
assert len(inv['files'])==43
checks.append('18 source extracts match baseline byte-for-byte; static inventory covers all 43 baseline Python files.')
history=[]
for c in m['history_commands']:history.extend(['$ '+' '.join(c),subprocess.check_output(c,cwd=repo,text=True).rstrip(),''])
assert (r/'evidence/version-history.txt').read_text()=='\n'.join(history)+'\n'
checks.append('Raw Git transcript replays exactly, retaining original blame whitespace.')
report=(r/'report.md').read_text()
expected=(r/'responses/05-corrected-report.md').read_text()
patch_text=(r/'responses/06-final-arithmetic.md').read_text().strip()
if patch_text.startswith('```'):patch_text='\n'.join(patch_text.splitlines()[1:-1])
for change in json.loads(patch_text)['replacements']:
    assert expected.count(change['old'])==1
    expected=expected.replace(change['old'],change['new'],1)
# Preserve the six original CLI responses; apply the separately recorded editorial update.
amendment=json.loads((r/'editorial-amendments.json').read_text())
assert amendment['baseline']=='3d58b3077520bdec4b0a13905119274adba012d1'
assert hashlib.sha256(expected.encode()).hexdigest()==amendment['input_report_sha256']
for change in amendment['replacements']:
    assert expected.count(change['old'])==1
    expected=expected.replace(change['old'],change['new'],1)
assert report==expected
for h in ['A1','A2','A3','A4','B1','B2','B3','B4','B5']:assert re.search(r'^#{1,3} '+h+r'[. :—–-]',report,re.M),h
assert len(report)<60000
assert not re.search(r'^#{1,6} .*\b(declaration|disclosure)\b',report,re.I|re.M)
assert '[AI-suggested]' in report
assert len(re.findall(r'^\| (?:S[123]|C[0-9]{2}|N[0-9]{2}) \[AI-suggested\]',report,re.M))==24
assert '| Component rows requiring modification/creation | 11 |' in report
assert '| Component rows requiring retest only | 13 |' in report
for path,a,b in re.findall(r'https://github.com/yy-y22/malaysiacrime/blob/'+base+r'/([^\s)#]+)#L(\d+)(?:-L(\d+))?',report):
 n=len(git('show',base+':'+path).decode().splitlines());assert 1<=int(a)<=int(b or a)<=n,(path,a,b,n)
checks.append('Final report is exactly stage5 plus the actual stage6 replacements and recorded editorial amendment, covers all nine rubric headings, marks suggestions and has no declaration/disclosure heading.')
for label,target in re.findall(r'!?\[([^\]]*)\]\(([^)]+)\)',report):
 if '://' not in target and not target.startswith('#'):assert (r/target).is_file(),target
for path in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',report):
 raw=(r/path).read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n';w,h=struct.unpack('>II',raw[16:24]);assert w>=1000 and h>=650,(path,w,h)
for p in (r/'graphs').glob('*.svg'):ET.parse(p)
checks.append('Local report links and four readable evidence/graph images exist; SVG documents parse.')
d=json.loads((r/'candidate-data.json').read_text());rows=d['rows'];byid={x['id']:x for x in rows};assert len(byid)==len(rows)
files={x['path'] for x in rows};edited={x['path'] for x in rows if x['action']=='modify'};new={x['path'] for x in rows if x['action']=='new'};retest=files-edited-new
assert len(edited)==7 and len(new)==3 and len(retest)==11 and len(files)==21
assert not git('ls-tree','-r','--name-only',base,'monitor/migrations').strip()
checks.append('Structured candidates deduplicate to 21 files: 7 existing edits, 3 proposed new and 11 retest-only files; new migrations absent at baseline.')
graph=json.loads((r/'graphs/graph-data.json').read_text())
levels={x['id']:0 for x in rows if x['level']=='0'}
for _ in rows:
 for a,b in graph['edges']:
  assert a in byid and b in byid
  if a in levels and (b not in levels or levels[b]>levels[a]+1):levels[b]=levels[a]+1
for x in rows:
 if x['level'].isdigit():assert levels[x['id']]==int(x['level']),(x['id'],levels.get(x['id']))
assert set(graph['support_only'])=={x['id'] for x in rows if not x['level'].isdigit()}
checks.append('Graph IDs and shortest semantic levels match all 24 table rows; supporting/new nodes remain unnumbered.')
changed=git('diff','--name-only',base).decode().splitlines();untracked=git('ls-files','--others','--exclude-standard').decode().splitlines()
assert all(p.startswith('docs/impact-analysis/23103329/') for p in changed+untracked)
assert not (repo/'monitor/migrations').exists()
checks.append('All changes are analysis artifacts; no feature, schema, migration or application dependency implementation.')
text='RERUN VALIDATION — assistant checks, not feature tests\nBaseline: '+base+'\n'+'\n'.join('PASS '+x for x in checks)+'\n'
(r/'evidence/validation.txt').write_text(text);print(text)
