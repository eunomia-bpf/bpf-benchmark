from pathlib import Path
import subprocess,concurrent.futures,json,time,os
R=Path('/workspaces/kprog-raw/arange166');W='/var/tmp/kprog-worktrees/kprog-arange166'
def work(line):
 row=line.split('\t');key=row[0]+'-'+row[2];req=R/(key+'.tsv');req.write_text(line+'\n');mem=R/(key+'-memory.txt')
 cmd='export PATH=/workspaces/kprog-raw/arange166/bin:$PATH OPT_PROFILE_DIR=/workspaces/kprog-raw/arange166/profiles/'+row[2]+'; export KPROG_FRONTEND_REGION_LOG=/workspaces/kprog-raw/arange166/'+row[2]+'-measurements.jsonl; ulimit -v 6291456; exec env ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py '+str(req)+' '+str(R/'gen')+' /var/tmp/kprog-tmp/arange166/generate/'+row[2]+' 1'
 with (R/(key+'-driver.log')).open('a') as log:
  p=subprocess.Popen(['bash','-c',cmd],cwd=W,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
  state={'pid':p.pid,'request':key,'peak_process_rss_kib':0,'peak_process_virtual_kib':0,'peak_tree_rss_kib':0}
  while p.poll() is None:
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
  state['returncode']=p.returncode;(R/(key+'-memory.json')).write_text(json.dumps(state,indent=2)+'\n');print(row[2],p.returncode,flush=True);return p.returncode
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:codes=list(pool.map(work,(R/'requests.tsv').read_text().splitlines()))
(R/'generation.rc').write_text(str(int(any(codes)))+'\n')
