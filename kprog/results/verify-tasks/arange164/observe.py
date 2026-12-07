from pathlib import Path
import json,subprocess,re,time
R=Path('/workspaces/kprog-raw/arange164/typed');S=Path('/var/tmp/kprog-tmp/arange164/typed');records={}
while True:
 for key in ['post-3JT6pR','post-7d0EC6','post-fSeJSO','post-pzCbRM']:
  if key in records:continue
  for p in (S/key).glob('*/cache/.build-*/generated/frontend-regions/region-0.opt.bc'):
   try:
    q=subprocess.run(['llvm-dis-18',str(p),'-o','-'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    if q.returncode:continue
    s=q.stdout;records[key]=dict(request=key,region=0,bitcode_bytes=p.stat().st_size,alloca_types=re.findall(r'alloca ([^,\n]+)',s),memcpy_bytes=re.findall(r'call void @llvm.memcpy[^\n]*?i64 (\d+)',s),lifetimes=s.count('call void @llvm.lifetime.'),lines=len(s.splitlines()),aggregate_local_allocas=len(re.findall(r'alloca (?:\[|%struct\.__kprog_values)',s)),state_type=re.search(r'%struct\.__kprog_boundary = type [^\n]+',s).group(0) if re.search(r'%struct\.__kprog_boundary = type [^\n]+',s) else None)
    (R/'region0-storage.json').write_text(json.dumps(list(records.values()),indent=2)+'\n')
   except FileNotFoundError:pass
 if (R/'generation.rc').exists():break
 time.sleep(1)
(R/'observe.done').write_text('complete\n')
