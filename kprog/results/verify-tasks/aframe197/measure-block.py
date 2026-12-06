import subprocess,re,json,collections
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-aframe197');R=Path('/workspaces/kprog-raw/aframe197');S=Path('/var/tmp/kprog-tmp/aframe197')
s=(S/'measure.c').read_text();preamble=s[:s.index('SEC("kprobe/trusted")')];records={}
for name,block in [('fb54968fbc',Path('/workspaces/kprog-raw/aframe190/lowering.c.txt').read_text()),('866b1c92ca',(R/'lowering.c.txt').read_text())]:
 (S/'block.c').write_text(preamble+'SEC("kprobe/trusted")\nint block(void *ctx) {\nARM64_SIM_ENTRY_RAW(ctx);\n'+block+'\narm64_l_39bc: return 1;\narm64_l_3864: return 0;\n}\n')
 cmd=[str(W/'kprog/stock-path/bin/clang'),'-w','-g','-O2','-mcpu=v4','-target','bpf','-D__TARGET_ARCH_arm64','-I',str(W/'vendor/libbpf/include/uapi'),'-I',str(W/'vendor/libbpf/src'),'--sysroot='+str(W/'.cache/qemu-arm64-root'),'-I',str(W/'.cache/qemu-arm64-root/usr/include/aarch64-linux-gnu'),'-fno-discard-value-names','-Xclang','-disable-llvm-passes','-emit-llvm','-c',str(S/'block.c'),'-o',str(S/'block.bc')]
 with (R/(name+'-block-clang.log')).open('w') as log: subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
 proc=subprocess.Popen(['llvm-dis-18',str(S/'block.bc'),'-o','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL,text=True)
 names=collections.Counter();functions=collections.Counter();fn=''
 for l in proc.stdout:
  if l.startswith('define '):fn=re.search(r'@([^ (]+)',l)[1]
  if ' = alloca ' in l:
   functions[fn]+=1;m=re.search(r'%([^ ]+) = alloca',l);names[re.sub(r'\.[0-9]+$','',m[1])]+=1
 assert proc.wait()==0
 records[name]=dict(total_allocas=sum(names.values()),by_function=dict(functions),by_name=dict(names))
 subprocess.run(['opt-18','-passes=function(simplifycfg,sroa)',str(S/'block.bc'),'-o',str(S/'block-sroa.bc')],check=True,stdin=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 q=subprocess.Popen(['llvm-dis-18',str(S/'block-sroa.bc'),'-o','-'],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL,text=True);phis=left=0
 for l in q.stdout:
  phis+=' = phi ' in l;left+=' = alloca ' in l
 assert q.wait()==0
 records[name]['after_sroa']=dict(phis=phis,allocas=left)

 print(name,'allocas',sum(names.values()),'block',functions['block'])
(R/'block-allocas.json').write_text(json.dumps(records,indent=2)+'\n')
