import os,sys,subprocess,json,re,collections,time
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-aframe189');raw=Path('/workspaces/kprog-raw/aframe189');scratch=Path('/var/tmp/kprog-tmp/aframe189')
sys.path.insert(0,str(root/'kprog/arm64'));os.environ['KPROG_ARM64_SYSROOT']=str(root/'.cache/qemu-arm64-root')
from trusted_specializer import b_flags
source=scratch/'source/trusted_arm64.bpf.c'
flags=[str(x) for x in b_flags() if x!='-g']+['-g0'];clang=str(root/'kprog/stock-path/bin/clang')
def run(phase,cmd):
 with (raw/(phase+'.log')).open('w') as log:
  p=subprocess.run(['/usr/bin/time','-v','-o',str(raw/(phase+'.time')),*cmd],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 with (raw/'phases.tsv').open('a') as f:f.write(phase+'\t'+str(p.returncode)+'\n')
 if p.returncode:sys.exit(p.returncode)
run('preprocess',[clang,*flags,'-E','-P',str(source),'-o',str(scratch/'candidate.i')])
run('diagnostic-frontend',[clang,*flags,'-Xclang','-disable-llvm-passes','-Xclang','-disable-lifetime-markers','-fno-discard-value-names','-emit-llvm','-c',str(scratch/'candidate.i'),'-o',str(scratch/'candidate.bc')])
run('state-simplify',['opt-18','-debug-pass-manager','-sroa-skip-mem2reg','-passes=function(early-cse,simplifycfg,sroa,early-cse,simplifycfg)',str(scratch/'candidate.bc'),'-o',str(scratch/'candidate-sliced.bc')])
c=collections.Counter();names=collections.Counter();funcs={};name=None
p=subprocess.Popen(['llvm-dis-18',str(scratch/'candidate-sliced.bc'),'-o','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,stdin=subprocess.DEVNULL)
for line in p.stdout:
 if line.startswith('define '):name=line.split('@',1)[1].split('(',1)[0];funcs[name]=collections.Counter()
 elif line.startswith('}'):name=None
 elif name:
  m=re.match(r'  (?:%[^=]+ = )?([a-z]+) ',line)
  if m:
   c[m[1]]+=1;funcs[name][m[1]]+=1
   if m[1]=='alloca':names[re.sub(r'[.0-9]+$','',line.strip().split(' = ')[0])]+=1
rc=p.wait();assert rc==0
out={'request':'post-5VMIVk','source_commit':'8a4e85509dbe5cb4f42bb633cd7e47a7654c9425','debug_mode':'g0 diagnostic, not B','instructions':dict(c),'allocations':c['alloca'],'allocation_names':names.most_common(20),'functions':{k:sum(v.values()) for k,v in funcs.items()}}
(raw/'candidate-instructions.json').write_text(json.dumps(out,indent=2)+'\n')
run('promotion',['opt-18','-debug-pass-manager','-passes=function(mem2reg),default<O2>',str(scratch/'candidate-sliced.bc'),'-o',str(scratch/'candidate-frontend.bc')])
