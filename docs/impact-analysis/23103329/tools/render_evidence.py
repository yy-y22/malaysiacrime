from pathlib import Path
from html import escape
import json, subprocess
root=Path(__file__).resolve().parents[1]
base='3d58b3077520bdec4b0a13905119274adba012d1'

def canvas(w,h,title,subtitle):
 return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">', '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L0,6 L9,3 z" fill="#49617c"/></marker><marker id="flag" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#a24956"/></marker></defs>',f'<rect width="{w}" height="{h}" fill="#f7f9fc"/>',f'<text x="30" y="42" font-family="Arial,sans-serif" font-size="28" font-weight="bold" fill="#192b43">{escape(title)}</text>',f'<text x="30" y="75" font-family="Arial,sans-serif" font-size="17" fill="#49617c">{escape(subtitle)}</text>']
def text(parts,x,y,lines,size=18,color='#192b43',weight='normal',gap=25):
 for i,line in enumerate(lines): parts.append(f'<text x="{x}" y="{y+i*gap}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(line)}</text>')
def box(parts,x,y,w,h,title,lines,sis=False):
 parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{"#fff0ed" if sis else "#ffffff"}" stroke="{"#a24956" if sis else "#a8b9cd"}" stroke-width="2"/>');text(parts,x+18,y+29,[title],18,weight='bold');text(parts,x+18,y+57,lines,16,gap=23)
def arrow(parts,d,label,x,y,dashed=False):
 parts.append(f'<path d="{d}" fill="none" stroke="{"#a24956" if dashed else "#49617c"}" stroke-width="2.4" marker-end="url(#{"flag" if dashed else "arrow"})"'+(' stroke-dasharray="7 5"' if dashed else '')+'/>')
 if label:
  width=len(label)*7.8+12
  parts.append(f'<rect x="{x-6}" y="{y-17}" width="{width}" height="24" rx="4" fill="#f7f9fc"/>');text(parts,x,y,[label],15)

p=canvas(1220,1000,'Baseline dependencies - subscription confirmation','Snapshot 3d58b30 | Arrows: caller/referrer -> dependency. Manual links are labelled.')
box(p,30,170,330,130,'monitor/urls.py',['imports views.* (L4)','binds subscribe (L8)','done template identifier (L9)'])
box(p,440,170,330,130,'monitor/views.py:subscribe',['saves the record (L23-25)','sends mail (L29-32)','redirects to done (L36)'],True)
box(p,850,150,330,190,'Providers used by subscribe',['SubscribeForm / Moniton','django.core.mail.send_mail','confirmation email template','Syntax + manual verification'])
box(p,30,440,330,100,'Django direct_to_template',['done-route binding (urls L9)','framework lookup; manual'])
box(p,440,440,330,100,'Template loader settings',['filesystem first, then apps','settings_default.py L58-60'])
box(p,850,420,330,110,'Production confirmation',['templates/monitor/','subscribe_done.html (SIS)'],True)
box(p,850,630,330,120,'App-local confirmation',['monitor/templates/monitor/','subscribe_done.html','selected by isolated tests'])
box(p,850,830,330,75,'templates/base.html',['production template extends it'])
arrow(p,'M360 235 L440 235','callable binding',365,146)
arrow(p,'M770 235 L850 235','calls / data',775,135)
arrow(p,'M195 300 L195 440','done route',210,380)
arrow(p,'M360 490 L440 490','loads name',366,412)
arrow(p,'M770 475 L850 475','normal',775,458)
arrow(p,'M730 540 L730 690 L850 690','test fallback',735,630)
arrow(p,'M1180 475 L1200 475 L1200 867 L1180 867','extends (L1)',1030,790)
arrow(p,'M605 170 L605 115 L195 115 L195 170','named redirect lookup (manual)',265,108)
text(p,30,940,['The view and production confirmation are the two starting targets (SIS).','Provider calls do not make those providers downstream consumers. No outcome flag exists in this baseline.'],17,gap=28)
p.append('</svg>'); (root/'graphs/baseline-dependencies.svg').write_text('\n'.join(p))

p=canvas(1270,800,'Ripple impact - reconstructed candidate set','Snapshot 3d58b30 | Arrows: changed surface -> potentially affected consumer; file-level scope.')
text(p,30,135,['LEVEL 0 - SIS'],17,weight='bold');text(p,470,135,['LEVEL 1'],17,weight='bold');text(p,910,135,['LEVEL 2'],17,weight='bold')
box(p,30,180,330,125,'S1 - monitor/views.py',['subscribe(): modify','failure/redirect behavior'],True)
box(p,30,460,330,125,'S2 - production done template',['templates/monitor/','subscribe_done.html: modify'],True)
box(p,470,180,330,125,'C1 - monitor/urls.py',['callable consumer + done route','retest only / later FPIS'])
box(p,470,460,330,125,'C2 - monitor/tests.py',['HTTP and response consumer','modify regression coverage'])
box(p,910,180,330,125,'C3 - app-local done template',['monitor/templates/monitor/','subscribe_done.html: modify'])
arrow(p,'M360 240 L470 240','export/config',365,223)
arrow(p,'M800 240 L910 240','template lookup',804,223)
arrow(p,'M360 275 L410 275 L410 490 L470 490','HTTP behavior',365,397)
arrow(p,'M360 525 L470 525','rendered output',365,549)
arrow(p,'M195 305 L195 460','proposed outcome flag',210,380,True)
text(p,30,655,['Solid: source-checked imports, HTTP contracts or framework configuration. All nodes were AI-suggested and source-checked.','Dashed: proposed warning-display data flow; not present in the baseline. Template lookup is manually verified, not AST-resolved.','Level-2 hand trace: S1 -> C1 -> C3, with test template directories cleared. See report B4 for the redirect boundary.','Technical sets: SIS 2 | CIS 5 | actual modified 4 | unmodified candidate 1 | discovered 0. Documentation is counted separately.'],16,gap=30)
p.append('</svg>'); (root/'graphs/ripple-impact.svg').write_text('\n'.join(p))
# Readable screenshots of actual tool output; no synthetic command results.
styles='''body{margin:0;background:#f3f6fa;color:#14253d;font-family:Arial,sans-serif}.sheet{padding:30px}h1{font-size:25px;margin:0 0 12px}p{font-size:16px;line-height:1.45;margin:0 0 18px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:white;border:1px solid #bccbdb;border-radius:8px;padding:22px;font-family:Menlo,monospace;font-size:15px;line-height:1.5;margin:0}footer{font-size:14px;margin-top:15px;color:#425972}'''
static=(root/'evidence/static-analysis.txt').read_text(); static=static[:static.index('\nmonitor/forms.py')]
static='Command: python2 docs/impact-analysis/23103329/tools/static_analysis.py\n\n'+static
history=(root/'evidence/version-history.txt').read_text(); lines=history.splitlines()
# Keep the first 7 history rows and the complete focused failure/refactor outputs.
start=history.index('$ git show --format=short --stat'); stop=history.index('$ git blame')
subset='\n'.join(lines[:8])+'\n[remaining history entries in raw transcript]\n\n'+history[start:stop]
for name,title,subtitle,content in [('static-analysis','Static analysis - actual baseline output','Python 2.7 AST extraction. Screenshot of the saved transcript; no application code was executed.',static),('version-history','Version history - actual Git output','Baseline ancestry only. Historical co-change suggests investigation; it does not prove impact.',subset)]:
 page='<!doctype html><meta charset="utf-8"><title>'+title+'</title><style>'+styles+'</style><main class="sheet"><h1>'+title+'</h1><p>'+subtitle+'</p><pre>'+escape(content)+'</pre><footer>Osman 23103329 | Source: '+name+'.txt | Snapshot: '+base[:8]+'</footer></main>'
 (root/'evidence'/('render-'+name+'.html')).write_text(page)
# Structure data used to validate the ripple graph against the candidate table.
(root/'graphs/ripple-data.json').write_text(json.dumps({'baseline':base,'nodes':json.loads((root/'baseline-candidates.json').read_text())['CIS'],'edges':[{'from':'S1','to':'C1','type':'export/configuration'},{'from':'C1','to':'C3','type':'manual template configuration'},{'from':'S1','to':'C2','type':'HTTP behavior'},{'from':'S2','to':'C2','type':'rendered output'}],'proposed_edges':[{'from':'S1','to':'S2','type':'outcome flag, not baseline'}]},indent=2)+'\n')
print('SVG graphs and evidence-rendering pages created.')

for graph in ('baseline-dependencies', 'ripple-impact'):
    (root/'graphs'/('render-'+graph+'.html')).write_text('<!doctype html><meta charset="utf-8"><title>'+graph+'</title><body style="margin:0"><img alt="'+graph+'" style="display:block" src="'+graph+'.svg"></body>')
