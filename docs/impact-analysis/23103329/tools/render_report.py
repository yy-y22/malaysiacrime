"""Render the actual final response and prepare an unpublished PR body."""
from pathlib import Path
import markdown,re,json,hashlib
r=Path(__file__).resolve().parents[1]
report=(r/'responses/05-corrected-report.md').read_text()
patch_text=(r/'responses/06-final-arithmetic.md').read_text().strip()
if patch_text.startswith('```'):
    patch_text='\n'.join(patch_text.splitlines()[1:-1])
patch=json.loads(patch_text)
for change in patch['replacements']:
    assert report.count(change['old'])==1,change['old']
    report=report.replace(change['old'],change['new'],1)
# Preserve the six original CLI responses; apply the separately recorded editorial update.
amendment=json.loads((r/'editorial-amendments.json').read_text())
assert amendment['baseline']=='3d58b3077520bdec4b0a13905119274adba012d1'
assert hashlib.sha256(report.encode()).hexdigest()==amendment['input_report_sha256']
for change in amendment['replacements']:
    assert report.count(change['old'])==1
    report=report.replace(change['old'],change['new'],1)
(r/'report.md').write_text(report)
style='''body{margin:0;background:#f5f7fa;color:#17324d;font:16px/1.65 Arial,sans-serif}main{max-width:1120px;margin:24px auto;background:white;padding:36px}h1{font-size:30px;line-height:1.3}h2{border-top:1px solid #d4dfe8;padding-top:22px;margin-top:32px}h3{margin-top:24px}table{border-collapse:collapse;width:100%;font-size:13px}th,td{border:1px solid #c6d2de;text-align:left;vertical-align:top;padding:9px;overflow-wrap:anywhere}th{background:#edf3f8}a{color:#175e98}code{font-family:Menlo,monospace;font-size:.86em;overflow-wrap:anywhere}pre{padding:16px;background:#edf3f8;white-space:pre-wrap;overflow-wrap:anywhere}img{max-width:100%;height:auto;display:block;margin:24px auto;border:1px solid #dae3ed}li{margin:7px 0}'''
for source,target,title in [('report.md','report-preview.html','Pause/resume impact analysis — logged rerun'),('prompt-log.md','prompt-log-preview.html','Actual executed prompt log')]:
 html=markdown.markdown((r/source).read_text(),extensions=['tables','fenced_code'])
 (r/target).write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+title+'</title><style>'+style+'</style><main>'+html+'</main></html>')
branch='assignment_osman_mohammedelamin';prefix='https://github.com/yy-y22/malaysiacrime/blob/'+branch+'/docs/impact-analysis/23103329/'
def remote(m):
 target=m[2]
 if '://' in target or target.startswith('#'):return m[0]
 lead=prefix.replace('https://github.com/','https://raw.githubusercontent.com/').replace('/blob/','/') if m[1].startswith('!') else prefix
 return m[1]+lead+target+m[3]
body=re.sub(r'(!?\[[^\]]*\]\()([^)]+)(\))',remote,report)
assert len(body)<60000
(r/'submission-pr-body.md').write_text(body)
print('Applied logged stage6 replacements and recorded editorial amendment; rendered report/log and prepared unpublished PR body.')
