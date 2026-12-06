from pathlib import Path
import time,json,os
raw=Path('/workspaces/kprog-raw/aframe202');out={}
while not (raw/'generation.rc').exists():
 for proc in Path('/proc').iterdir():
  if not proc.name.isdigit():continue
  try:
   args=(proc/'cmdline').read_bytes().replace(b'\0',b' ').decode()
   if 'aframe202' not in args or not any(x in args for x in ['clang -include','opt-18 -passes']):continue
   stat=(proc/'status').read_text();rss=int(next(x for x in stat.splitlines() if x.startswith('VmRSS:')).split()[1]);phase='preprocess' if ' -E ' in args else 'frontend' if ' -disable-llvm-passes ' in args else 'early-passes'
   k=proc.name;v=out.setdefault(k,dict(phase=phase,args=args,peak_rss_kib=0));v['peak_rss_kib']=max(v['peak_rss_kib'],rss)
  except (FileNotFoundError,ProcessLookupError,PermissionError,StopIteration):continue
 (raw/'phase-sampled.json').write_text(json.dumps(out,indent=2)+'\n');time.sleep(0.25)
