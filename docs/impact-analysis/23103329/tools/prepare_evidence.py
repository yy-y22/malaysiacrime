from pathlib import Path
from html import escape
import json,subprocess
r=Path(__file__).resolve().parents[1];e=r/'evidence'
inv=json.loads((e/'static-inventory.json').read_text())
rows=['STATIC ANALYSIS — selected actual inventory rows','Command: sh docs/impact-analysis/23103329/tools/run-static-analysis.sh','Output: --json | baseline '+inv['snapshot'],'Python '+inv['python']+' | parsed files '+str(len(inv['files'])),'Assistant-executed. Syntax is not resolved dependency evidence.','Complete rows retained in static-inventory.json.','']
for path in ['monitor/models.py','monitor/forms.py','monitor/views.py','monitor/management/commands/send_all.py']:
 rows.append(path)
 for v in inv['files'][path]:
  k,val,scope=v['kind'],v['value'],v['scope'];show=False
  if path.endswith('models.py') or path.endswith('forms.py'):show=k in ('class','inherits','from_import')
  elif path.endswith('views.py'):show=(k=='from_import' and val in ('models.Moniton','forms.SubscribeForm')) or (k=='function' and val in ('subscribe','information')) or (k=='call_syntax' and scope in ('subscribe','information') and val in ('form_class','form.is_valid','form.save','moniton.save','get_object_or_404','render_to_response'))
  else:show=(k=='from_import' and val in ('monitor.models.Moniton','crime.models.Crime')) or k=='function' or (k=='call_syntax' and val in ('Moniton.objects.all','Crime.objects.filter','get_template','send_mail'))
  if show:rows.append('  L%-3s %-12s %-14s %s'%(v['line'],k,scope,val))
 rows.append('')
(e/'static-screen.txt').write_text('\n'.join(rows).rstrip()+'\n')
cmd=['git','show','--format=short','--stat','ee2a749','308c353','5812aa2']
(e/'history-screen.txt').write_text('$ '+' '.join(cmd)+'\n'+subprocess.check_output(cmd,text=True))
style='body{margin:0;background:#f6f8fb;color:#17324d;font-family:Arial,sans-serif}main{padding:28px}h1{font-size:25px}p{font-size:15px;line-height:1.5}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:white;border:1px solid #b9cadb;border-radius:8px;padding:20px;font:14px/1.6 Menlo,monospace}'
for name,title,source in [('static-analysis','Static analysis — actual captured output','static-screen.txt'),('version-history','Git history — actual captured output','history-screen.txt')]:
 (e/('render-'+name+'.html')).write_text('<!doctype html><meta charset="utf-8"><title>'+title+'</title><style>'+style+'</style><main><h1>'+title+'</h1><p>Faithful display of captured output. Baseline 3d58b30.<br>Assistant-executed, not a claim of student verification. Full outputs and commands are saved.</p><pre>'+escape((e/source).read_text())+'</pre></main>')
print('Prepared new displays from fresh evidence; no simulated command output.')
