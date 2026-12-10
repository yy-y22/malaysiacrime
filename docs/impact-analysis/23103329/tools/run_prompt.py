"""Execute a real staged prompt and retain exact input/response provenance."""
from pathlib import Path
import subprocess,json,datetime,hashlib,sys
r=Path(__file__).resolve().parents[1];repo=r.parents[2]
name=sys.argv[1];prompt=r/'prompts'/(name+'.txt');response=r/'responses'/(name+'.md')
start=datetime.datetime.now(datetime.timezone.utc)
logroot=Path.home()/'.gstack/projects/yy-y22-malaysiacrime/prompt-runs'
logroot.mkdir(parents=True,exist_ok=True)
runid=start.strftime('%Y%m%dT%H%M%S%fZ')+'-'+name
log=logroot/(runid+'.events.jsonl');errlog=logroot/(runid+'.stderr.txt')
cmd=['codex','exec','--ephemeral','--json','--color','never','--sandbox','read-only','--cd',str(repo),'--output-last-message',str(response),'-']
meta={'stage':name,'started_utc':start.isoformat(),'command':cmd,'prompt_sha256':hashlib.sha256(prompt.read_bytes()).hexdigest(),'status':'running','private_event_log':str(log),'private_stderr_log':str(errlog)}
record=r/'responses'/(name+'.execution.json');record.write_text(json.dumps(meta,indent=2)+'\n')
with prompt.open('rb') as inp,log.open('wb') as out,errlog.open('wb') as err:
 p=subprocess.run(cmd,stdin=inp,stdout=out,stderr=err)
meta.update({'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'exit_code':p.returncode,'status':'completed' if p.returncode==0 and response.exists() and response.stat().st_size else 'failed','response_sha256':hashlib.sha256(response.read_bytes()).hexdigest() if response.exists() else None})
for line in log.read_text().splitlines():
 try:event=json.loads(line)
 except ValueError:continue
 if event.get('type')=='thread.started':meta['thread_id']=event.get('thread_id')
 if event.get('type')=='turn.completed':meta['usage']=event.get('usage')
record.write_text(json.dumps(meta,indent=2)+'\n')
print(json.dumps({'stage':name,'status':meta['status'],'exit_code':p.returncode,'response_bytes':response.stat().st_size if response.exists() else 0}))
sys.exit(p.returncode if meta['status']=='completed' else p.returncode or 1)
