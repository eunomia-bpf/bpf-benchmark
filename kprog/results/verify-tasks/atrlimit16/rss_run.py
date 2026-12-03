import subprocess,time,os,json
from pathlib import Path
r=Path('/workspaces/kprog-raw/atrlimit16')
p=subprocess.Popen(['taskset','-c','8-19','python3',str(r/'contract_ir.py')],stdin=subprocess.DEVNULL)
peak=0
while p.poll() is None:
 procs={}
 for d in Path('/proc').iterdir():
  if not d.name.isdigit():continue
  try:
   status=dict(l.split(':',1) for l in (d/'status').read_text().splitlines() if ':' in l)
   procs[int(d.name)]=(int(status['PPid']),int(status.get('VmRSS','0 kB').split()[0]))
  except (OSError,ValueError,KeyError):pass
 owned={p.pid};changed=True
 while changed:
  more={pid for pid,(ppid,rss) in procs.items() if ppid in owned}
  changed=not more.issubset(owned);owned|=more
 rss=sum(procs.get(pid,(0,0))[1] for pid in owned)+procs.get(os.getpid(),(0,0))[1]
 peak=max(peak,rss)
 if rss>4*1024*1024:
  for pid in sorted(owned,reverse=True):
   try:os.kill(pid,15)
   except ProcessLookupError:pass
  (r/'rss-limit.json').write_text(json.dumps(dict(peak_kb=peak,pids=sorted(owned))))
  break
 time.sleep(0.5)
rc=p.wait()
(r/'rss-result.json').write_text(json.dumps(dict(returncode=rc,peak_kb=peak)))
raise SystemExit(rc)
