from pathlib import Path
import subprocess,json
raw=Path('/workspaces/kprog-raw/aframe215');tmp=Path('/var/tmp/kprog-tmp/aframe215')
def run(args):
 r=subprocess.run([str(a) for a in args],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if r.returncode:raise RuntimeError(str(args[:3])+': '+r.stderr[:500])
 return r.stdout.strip()
result={}
for arch,source in [('host','host.c'),('bpf','focused.c')]:
 flags=[] if arch=='host' else ['-target','bpf']
 bc=tmp/(arch+'.raw.bc')
 run(['clang-18',*flags,'-g','-O2','-Xclang','-disable-llvm-passes','-emit-llvm','-c',tmp/source,'-o',bc])
 for kind,passes in [('baseline','function(simplifycfg),default<O2>'),('candidate','function(simplifycfg,mem2reg),default<O2>')]:
  out=tmp/(arch+'.'+kind+'.bc');run(['opt-18','-passes='+passes,bc,'-o',out])
  artifact=tmp/(arch+'.'+kind+('.o' if arch=='bpf' else '.exe'))
  run(['clang-18',*flags,'-O2',*(['-c'] if arch=='bpf' else []),out,'-o',artifact])
  if arch=='host':result[kind]=run([artifact])
assert result['baseline']==result['candidate'],result
result['bsame']=run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',tmp/'bpf.baseline.o',tmp/'bpf.candidate.o'])
assert result['bsame'].startswith('same '),result
(raw/'pipeline-unit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
