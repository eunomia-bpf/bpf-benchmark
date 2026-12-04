from pathlib import Path
import sys,json,time,subprocess,concurrent.futures as cf,shutil,resource
resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
W=Path('/var/tmp/kprog-worktrees/kprog-xspill');R=Path('/workspaces/kprog-raw/xspill');S=Path('/var/tmp/kprog-tmp/xspill/selected');S.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(W/'kprog'));import verifier_shaping as v
def one(job):
 arch,row=job;post=row[2];key=row[0]+'-'+post;default=R/('default-'+arch)/key
 g=json.loads((default/'gen.json').read_text())
 prior=R/(post+'-selection.json')
 if prior.exists() and (R/('selected-'+arch)/key/'gen.json').exists():return json.loads(prior.read_text())
 if g['status']!='generated':return dict(post=post,status='generation-error',error=g['error'])
 options=[]
 for suffix in ['-options.json','-extra-options.json']:
  p=R/(post+suffix)
  if p.exists():options.extend(json.loads(p.read_text()))
 valid=[x for x in options if 'frame' in x]
 if not valid:return dict(post=post,status='no completed option')
 baseline=next(x for x in valid if x['option']=='default')
 chosen=min(valid,key=lambda x:x['frame'])
 d=R/('selected-'+arch)/key;d.mkdir(parents=True,exist_ok=True)
 name='trusted_'+arch;obj=d/(name+'.bpf.o');t=time.monotonic()
 rec=dict(post=post,app=row[1],arch=arch,option=chosen['option'],flags=chosen['flags'],measured_frame=chosen['frame'],default_measured_frame=baseline['frame'])
 try:
  if chosen['frame']>=baseline['frame']:
   shutil.copyfile(default/(name+'.bpf.o'),obj);rec['option']='default';rec['flags']=[]
  else:
   work=S/post;work.mkdir(exist_ok=True);source=work/(name+'.c')
   lowered=Path(chosen['lowered'])
   def run(cmd):
    cmd=list(map(str,cmd))
    if '-stop-before=prologepilog' in cmd:
     if chosen['option']=='direct-llc':
      cmd=['llc-18','-O1' if arch=='x86' else '-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-stop-before=prologepilog',str(lowered),'-o',str(source.with_suffix('.before.mir'))]
     for flag in chosen['flags']:cmd.extend(['-mllvm',flag])
    with (d/'compilation.log').open('a') as f:
     f.write(json.dumps(cmd)+'\n');f.flush()
     p=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError('compile exit '+str(p.returncode))
   flags=['-w','-g','-O1' if arch=='x86' else '-O2','-mcpu=v4','-target','bpf','-mllvm','-bpf-stack-size=4096']
   v.frame_allocation('/usr/lib/llvm-18/bin/clang',source,lowered,obj,run,arch=arch,flags=flags)
  shutil.copyfile(default/(name+'.proof.o'),d/(name+'.proof.o'))
  art=json.loads((default/'artifacts.json').read_text());art['native_proof_object']=str(d/(name+'.proof.o'));art['simulator_object']=str(obj)
  (d/'artifacts.json').write_text(json.dumps(art))
  g.update(compiler_option_trial=rec,retained_default=str(default/'gen.json'))
  (d/'gen.json').write_text(json.dumps(g)+'\n');rec['status']='generated'
 except Exception as e:rec.update(status='error',error=str(e))
 rec['seconds']=round(time.monotonic()-t,1);(R/(post+'-selection.json')).write_text(json.dumps(rec,indent=2)+'\n')
 print(post,rec['option'],rec['status'],rec['seconds'],flush=True);return rec
while not (R/'extra-probe.done').exists() or not (R/'default.exit').exists():time.sleep(5)
jobs=[(arch,l.split('\t')) for arch in ['arm64','x86'] for l in (R/('requests-'+arch+'.tsv')).read_text().splitlines()]
with cf.ThreadPoolExecutor(2) as pool:records=list(pool.map(one,jobs))
(R/'selection.json').write_text(json.dumps(records,indent=2)+'\n')
(R/'selection.done').write_text('done\n')
