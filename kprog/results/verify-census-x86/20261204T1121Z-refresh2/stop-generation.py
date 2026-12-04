from pathlib import Path
import subprocess,json,os,signal,datetime,gzip
R=Path('/workspaces/kprog-raw/xcensus21');root=int((R/'generate.pid').read_text());worker=int((R/'generation-worker.pid').read_text());sid=os.getsid(root);assert sid==root
ps=[]
for l in subprocess.check_output(['ps','-eo','pid,ppid,sid,stat,etime,args'],text=True).splitlines()[1:]:
 r=l.split(None,5)
 if int(r[2])==sid:ps.append(dict(pid=int(r[0]),ppid=int(r[1]),sid=int(r[2]),stat=r[3],elapsed=r[4],args=r[5]))
record=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='session closeout; incomplete generation remains pending',root=root,worker=worker,processes=ps,signals=[],preserved_logs=[])
# Completed gen.json/B files remain in gen/. Retain partial textual logs separately.
S=Path('/var/tmp/kprog-tmp/xcensus21');dest=R/'interrupted-logs'
for p in S.rglob('*'):
 if p.is_file() and p.suffix in ('.log','.json'):
  d=dest/(str(p.relative_to(S))+'.gz');d.parent.mkdir(parents=True,exist_ok=True)
  with gzip.open(d,'wb') as f:f.write(p.read_bytes())
  record['preserved_logs'].append(str(d))
# The generation worker dispatches queued requests. Stop it before its children.
for pid in [worker]+[r['pid'] for r in reversed(ps) if r['pid'] not in (root,worker)]:
 try:os.kill(pid,signal.SIGTERM);record['signals'].append(dict(pid=pid,signal='TERM'))
 except ProcessLookupError:record['signals'].append(dict(pid=pid,state='already exited'))
(R/'generation-stop.json').write_text(json.dumps(record,indent=2));print('stopped generation dispatch and',len(record['signals'])-1,'owned descendants; completed B preserved')
