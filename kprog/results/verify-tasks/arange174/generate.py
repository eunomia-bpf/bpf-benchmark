from pathlib import Path
import subprocess,concurrent.futures,json,time,os,signal
R=Path('/workspaces/kprog-raw/arange174');W='/var/tmp/kprog-worktrees/kprog-arange174'
deadline=time.monotonic()+5400
def work(line):
 row=line.split('\t');key=row[0]+'-'+row[2];req=R/(key+'.tsv');req.write_text(line+'\n');mem=R/(key+'-memory.txt')
 started=time.monotonic()
 cmd='export CLANG=/workspaces/kprog-raw/arange174/bin/clang KPROG_REQUEST='+row[2]+'; export KPROG_FRONTEND_REGION_LOG=/workspaces/kprog-raw/arange174/'+row[2]+'-measurements.jsonl; export KPROG_FRAME_WEB_MEMORY_LOG=/workspaces/kprog-raw/arange174/'+row[2]+'-frame-memory.jsonl; ulimit -v 6291456; exec env ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py '+str(req)+' '+str(R/'gen')+' /var/tmp/kprog-tmp/arange174/generate/'+row[2]+' 1'
 with (R/(key+'-driver.log')).open('a') as log:
  p=subprocess.Popen(['bash','-c',cmd],cwd=W,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
  state={'pid':p.pid,'request':key,'peak_process_rss_kib':0,'peak_process_virtual_kib':0,'peak_tree_rss_kib':0}
  while p.poll() is None:
   if time.monotonic() >= deadline:
    os.killpg(p.pid,signal.SIGTERM);p.wait();state['deadline_reached']=True;break
   info={}
   for d in Path('/proc').iterdir():
    if not d.name.isdigit():continue
    try:
     v={x.split(':',1)[0]:x.split(':',1)[1].strip().split()[0] for x in (d/'status').read_text().splitlines() if ':' in x and x.split(':',1)[1].strip()};info[int(d.name)]=v
    except (FileNotFoundError,ProcessLookupError,PermissionError):pass
   ids={p.pid}
   while True:
    new=ids|{i for i,v in info.items() if int(v.get('PPid',0)) in ids}
    if new==ids:break
    ids=new
   vs=[info[i] for i in ids if i in info]
   state['peak_process_rss_kib']=max([state['peak_process_rss_kib']]+[int(v.get('VmHWM',0)) for v in vs]);state['peak_process_virtual_kib']=max([state['peak_process_virtual_kib']]+[int(v.get('VmPeak',0)) for v in vs]);state['peak_tree_rss_kib']=max(state['peak_tree_rss_kib'],sum(int(v.get('VmRSS',0)) for v in vs))
   (R/(key+'-memory.json')).write_text(json.dumps(state)+'\n');time.sleep(.5)
  
  if p.returncode:
   try:os.killpg(p.pid,signal.SIGTERM)
   except ProcessLookupError:pass
  state['generation_seconds']=round(time.monotonic()-started,3);state['returncode']=p.returncode;(R/(key+'-memory.json')).write_text(json.dumps(state,indent=2)+'\n');print(row[2],p.returncode,flush=True);return p.returncode
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:codes=list(pool.map(work,sorted((R/'requests.tsv').read_text().splitlines(), key=lambda line: ('retkprobe' not in line, line))))
(R/'generation.rc').write_text(str(int(any(codes)))+'\n')
