from pathlib import Path
import sys,os,json,re,subprocess,time,concurrent.futures as cf,struct,resource,shutil
resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
W=Path('/var/tmp/kprog-worktrees/kprog-xspill');R=Path('/workspaces/kprog-raw/xspill');S=Path('/var/tmp/kprog-tmp/xspill/probe');S.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(W/'kprog'));import verifier_shaping as v
from elftools.elf.elffile import ELFFile
variants={'default':[], 'ilpmin':['-enable-misched=true','-misched=ilpmin'], 'burr':['-pre-RA-sched=list-burr'],'source':['-pre-RA-sched=source'],'no-licm':['-disable-machine-licm','-disable-licm-promotion','-enable-gvn-hoist=false'],'split-size':['-split-spill-mode=size'],'remat':['-regalloc-cheap-remat-weight=0','-regalloc-expensive-remat-weight=0'],'ilpmin-size':['-enable-misched=true','-misched=ilpmin','-split-spill-mode=size']}
def run(cmd,out):
 p=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,stdin=subprocess.DEVNULL)
 if p.returncode:raise RuntimeError(p.stderr[-1600:])
def measure(job):
 arch,row=job;post=row[2];d=S/post;d.mkdir(exist_ok=True)
 prior=R/(post+'-extra-options.json')
 if prior.exists():
  cached=json.loads(prior.read_text())
  if len(cached)==len(variants) or (len(cached)==1 and cached[0].get('frame',99999)<=512):return cached
 while not (R/('default-'+arch)/(row[0]+'-'+post)/'gen.json').exists():time.sleep(3)
 sources=list(Path('/var/tmp/kprog-tmp/xspill/default-'+arch).glob('*'+post+'/cache/*/generated/*.bounds.bc'))
 if not sources:return dict(post=post,error='no lowered BC')
 lowered=sources[0];default_obj=R/('default-'+arch)/(row[0]+'-'+post)/('trusted_'+arch+'.bpf.o')
 out=[]
 for name,options in variants.items():
  t=time.monotonic();rec=dict(post=post,arch=arch,option=name,flags=options,lowered=str(lowered));base=d/name;source=base.with_suffix('.c')
  def execute(cmd):
   cmd=list(map(str,cmd))
   if len(cmd)>1 and cmd[1].endswith('/verifier_shaping.py'):
    shutil.copyfile(cmd[2],cmd[3]);return
   if '-stop-before=prologepilog' in cmd and name=='direct-llc':
    cmd=['llc-18','-O1' if arch=='x86' else '-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-stop-before=prologepilog',str(lowered),'-o',str(base.with_suffix('.before.mir'))]
   if '-stop-before=prologepilog' in cmd:
    for option in options:cmd.extend(['-mllvm',option])
   if '-start-before=prologepilog' in cmd:
    cmd[cmd.index('-filetype=obj')]='-stop-after=prologepilog'
    cmd[cmd.index('-o')+1]=str(base.with_suffix('.final.mir'))
   if post=='post-JnVyYp':cmd=[c.replace('-bpf-stack-size=4096','-bpf-stack-size=65536') for c in cmd]
   run(cmd,None)
  try:
   flags=['-w','-g','-O1' if arch=='x86' else '-O2','-mcpu=v4','-target','bpf','-mllvm','-bpf-stack-size=4096']
   v.frame_allocation('/usr/lib/llvm-18/bin/clang',source,lowered,base.with_suffix('.o'),execute,arch=arch,flags=flags)
   final=base.with_suffix('.final.mir')
   sizes=[];objects=[]
   with final.open() as f:
    for line in f:
     m=re.match(r'  stackSize: +(\d+)',line)
     if m:sizes.append(int(m[1]))
     m=re.search(r'type: (default|spill-slot),.*offset: (-?\d+), size: (\d+)',line)
     if m:objects.append(dict(kind=m[1],offset=int(m[2]),size=int(m[3])))
   rec.update(frame=max(sizes,default=0),frame_objects=objects,measurement_stage='unpacked MIR' if arch=='x86' else 'final frame')
  except Exception as e:rec['error']=str(e)
  rec['seconds']=round(time.monotonic()-t,1);out.append(rec)
  (R/(post+'-extra-options.json')).write_text(json.dumps(out,indent=2)+'\n')
  print(post,name,rec.get('frame'),rec.get('error','')[:180],rec['seconds'],flush=True)
  for p in d.glob(name+'.*.mir'):p.unlink()
  if name=='default' and rec.get('frame',99999)<=512:break
 return out

variants={'direct-llc':[], 'sink':['-disable-spill-hoist','-sink-insts-to-avoid-spills'], 'basic':['-regalloc=basic']}

row=next(l.split('\t') for l in (R/'requests-x86.tsv').read_text().splitlines() if 'post-JnVyYp' in l)
result=measure(('x86',row))
(R/'closeout/jn-extra-finished.json').write_text(json.dumps(result,indent=2)+'\n')
