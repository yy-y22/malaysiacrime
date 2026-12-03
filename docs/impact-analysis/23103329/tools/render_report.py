from __future__ import print_function
import os
import markdown
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
source=open(os.path.join(root,'report.md'),'rb').read().decode('utf-8')
body=markdown.markdown(source, extensions=['tables'])
style='''body{font-family:Arial,sans-serif;margin:0;background:#f5f7fa;color:#192b43;line-height:1.6}main{max-width:1060px;margin:25px auto;background:white;padding:40px}h1{font-size:30px}h2{border-top:1px solid #d7e0e9;padding-top:24px;margin-top:34px}h3{margin-top:24px}table{border-collapse:collapse;width:100%;font-size:14px;margin:20px 0}td,th{border:1px solid #c8d2df;padding:10px;text-align:left;vertical-align:top}th{background:#eff4f8}blockquote{background:#fff3dd;border-left:5px solid #bf861c;margin:20px 0;padding:10px 20px}img{display:block;max-width:100%;height:auto;margin:25px auto;border:1px solid #dde4ec}a{color:#165ca3}code{font-family:Menlo,monospace;font-size:.9em;overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f4f8;padding:18px}li{margin-bottom:6px}'''
page=u'<!doctype html><meta charset="utf-8"><title>Osman 23103329 - retrospective impact-analysis draft</title><style>'+style+u'</style><main>'+body+u'</main>'
open(os.path.join(root,'report-preview.html'),'wb').write(page.encode('utf-8'))
print('Created report-preview.html')
