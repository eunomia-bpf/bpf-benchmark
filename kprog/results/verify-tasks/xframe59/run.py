from pathlib import Path
import sys,json,time,subprocess,importlib.util,concurrent.futures as cf
R=Path('/workspaces/kprog-raw/xframe59');S=Path('/var/tmp/kprog-tmp/xframe59')
spec=importlib.util.spec_from_file_location('remat',R/'remat-spills.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def one(post):
 start=time.monotonic();src=Path('/var/tmp/kprog-tmp/xframe57')/post/'trusted_x86.bpf.packed.mir';dst=S/(post+'.mir')
 text,record=m.remat(src.read_text(),[]);dst.write_text(text+chr(10))
 record.update(request=post,source=str(src),scope='Compiler suffix replay; rematerialize constants and immutable global bases from auxiliary spill cells')
 (R/(post+'-rewrite.json')).write_text(json.dumps(record,indent=2))
 with (R/(post+'-compile.log')).open('w') as log:
  p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-filetype=obj',str(dst),'-o',str(R/(post+'.o'))],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 record.update(exit=p.returncode,compile_seconds=round(time.monotonic()-start,2))
 (R/(post+'-step.json')).write_text(json.dumps(record,indent=2))
 print(post,'removed',record['cells_removed'],'reads',record['reads_replaced'],'exit',p.returncode,'seconds',record['compile_seconds'],flush=True)
with cf.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(one,['post-MtIuQx','post-6yvtCV']))
(R/'finished').write_text('complete'+chr(10))
