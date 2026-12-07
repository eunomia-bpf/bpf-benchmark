import json,time
from pathlib import Path
root=1235280;seen={root};out={}
while Path('/proc/'+str(root)).exists():
 for p in Path('/proc').iterdir():
  if not p.name.isdigit():continue
  try:
   stat=(p/'stat').read_text().split();pid=int(stat[0]);ppid=int(stat[3])
   if ppid in seen:seen.add(pid)
   if pid not in seen:continue
   args=(p/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')
   if '/clang' not in args or '.bpf.c' not in args:continue
   status=(p/'status').read_text();h=next(int(x.split()[1]) for x in status.splitlines() if x.startswith('VmHWM:'))
   stage='preprocess' if ' -E ' in args else 'frontend'
   out[stage]=max(h,out.get(stage,0))
  except (FileNotFoundError,ProcessLookupError,StopIteration):pass
 Path('/workspaces/kprog-raw/agenerr151/frontend-rss.json').write_text(json.dumps(out,indent=2)+'\n')
 time.sleep(0.2)
