import subprocess,resource,json,concurrent.futures,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
r=Path('/workspaces/kprog-raw/aframe272');t=Path('/var/tmp/kprog-tmp/aframe272');c='/var/tmp/kprog-worktrees/kprog-aframe270/kprog/arm64/.build/optimizer-region';source='/var/tmp/kprog-tmp/aframe270/generated-final.bc'
variants={'remat':[('--repack-remat','0'),('opt','function(sroa,simplifycfg,dce,sink),globaldce'),('--schedule','0'),('--scalar-late','0'),('--compact-align','0')], 'snapshots':[('--snapshots','0'),('opt','function(sroa,simplifycfg,dce,sink),globaldce'),('--scalar-late','0'),('--compact-align','0')], 'partition':[('--reshape-at-optional','cond.false2920780.i.i','64'),('opt','function(sroa,simplifycfg),globaldce'),('--repack-remat','0'),('--schedule','0'),('opt','function(sroa,simplifycfg,dce,sink),globaldce'),('--scalar-late','0'),('--compact-align','0')]}
def work(k,seq):
 rows=[];current=source
 with (r/(k+'.driver.log')).open('w') as log:
  for n,(mode,*args) in enumerate(seq):
   out=t/(k+str(n)+'.bc');cmd=['opt-18','-passes='+args[0],current,'-o',out] if mode=='opt' else [c,current,out,mode,*args]
   start=time.monotonic();p=subprocess.run(list(map(str,cmd)),stdin=subprocess.DEVNULL,stdout=log,stderr=log);rows.append(dict(command=list(map(str,cmd)),rc=p.returncode,seconds=time.monotonic()-start));(r/(k+'.stages.json')).write_text(json.dumps(rows,indent=2))
   if p.returncode: return
   current=out
  for name,exe,stop in [('frames','/var/tmp/kprog-tmp/aframe230/measure-final-frames','-stop-after=prologepilog'),('live','/var/tmp/kprog-tmp/aframe238/segment-bound','-stop-before=regallocbasic')]:
   with (r/(k+'.'+name+'.log')).open('w') as f:
    p=subprocess.run([exe,str(current),stop,'-regalloc=basic','-bpf-stack-size=65536'],stdin=subprocess.DEVNULL,stdout=f,stderr=f)
   (r/(k+'.'+name+'.rc')).write_text(str(p.returncode))
 (r/(k+'.done')).write_text(str(current))
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: list(pool.map(lambda kv:work(*kv),variants.items()))
(r/'variants.done').write_text('done')
