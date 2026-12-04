from pathlib import Path
import os,sys,json,time,signal,subprocess
r=Path('/workspaces/kprog-raw/formal91'); label=sys.argv[1]; command=sys.argv[2:]
os.environ['LEAN_NUM_THREADS']='2';os.sched_setaffinity(0,{16,17,18,19}); start=time.time(); peak=0; cutoff=False
with (r/(label+'.log')).open('x') as log:
 p=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 (r/(label+'.pid')).write_text(str(p.pid)+'\n')
 while p.poll() is None:
  rows=[tuple(map(int,x.split())) for x in subprocess.check_output(['ps','-eo','pid=,ppid='],text=True).splitlines()]
  owners={p.pid}
  while True:
   new=owners|{pid for pid,ppid in rows if ppid in owners}
   if new==owners:break
   owners=new
  total=0
  for pid in owners:
   try:
    for line in Path(f'/proc/{pid}/smaps_rollup').read_text().splitlines():
     if line.startswith('Pss:'):total+=int(line.split()[1]);break
   except (FileNotFoundError,ProcessLookupError,PermissionError):pass
  peak=max(peak,total)
  if total>8*1024*1024:
   cutoff=True;os.killpg(p.pid,signal.SIGTERM)
  time.sleep(.5)
 receipt=dict(command=command,exit=p.returncode,seconds=round(time.time()-start,2),peak_pss_kib=peak,memory_cutoff=cutoff,cpus=[16,17,18,19],memory_limit_gib=8,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
 (r/(label+'.json')).write_text(json.dumps(receipt,indent=2)+'\n');(r/(label+'.exit')).write_text(str(p.returncode)+'\n')
 print(json.dumps(receipt),flush=True)

sys.exit(p.returncode if p.returncode is not None else 2)
