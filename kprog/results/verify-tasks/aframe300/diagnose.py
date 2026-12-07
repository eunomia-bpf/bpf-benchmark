from pathlib import Path
import subprocess,os,json
R=Path('/workspaces/kprog-raw/aframe300');S=Path('/var/tmp/kprog-tmp/aframe300/diagnostic');S.mkdir(exist_ok=True)
C=Path('/var/tmp/kprog-worktrees/kprog-aframe300/kprog/arm64/.build/optimizer-region')
old=Path('/var/tmp/kprog-tmp/aframe296/generated-final.bc');current=old
sequence=[('--reshape-at-optional',['cond.false2900144.i.i','64']),('opt',['function(sroa,simplifycfg),globaldce']),('--repack-remat',['0']),('--schedule',['0']),('opt',['function(sroa,simplifycfg,dce,sink),globaldce']),('--scalar-late',['0']),('--compact-align',['0']),('--specialize-capture-accesses',['0']),('--split-capture',['0']),('--scalar-capture',['0']),('--frame-lifetimes',['0']),('--order-frame',['0'])]
with (R/'diagnostic.log').open('w') as log:
 for i,(mode,args) in enumerate(sequence):
  dest=S/f'{i:02d}.bc';cmd=['opt-18','-passes='+args[0],str(current),'-o',str(dest)] if mode=='opt' else [str(C),str(current),str(dest),mode,*args]
  subprocess.run(['taskset','-c','8-19',*cmd],stdin=subprocess.DEVNULL,stdout=log,stderr=log,check=True)
  if current!=old:current.unlink()
  current=dest
 with (R/'diagnostic-frames.log').open('w') as frames:
  subprocess.run(['taskset','-c','8-19','/var/tmp/kprog-tmp/aframe230/measure-final-frames',str(current),'-stop-after=prologepilog','-regalloc=greedy','-bpf-stack-size=65536'],stdin=subprocess.DEVNULL,stdout=frames,stderr=log,check=True)
(R/'diagnostic.done').write_text(str(current)+'\n')
