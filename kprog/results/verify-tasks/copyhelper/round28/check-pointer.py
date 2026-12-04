from pathlib import Path
import subprocess,json,re
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper27');R=Path('/workspaces/kprog-raw/copyhelper27');S=Path('/var/tmp/kprog-tmp/copyhelper27/pointer-input');S.mkdir(parents=True,exist_ok=True)
p='kprog/arm64/arm64_sim_local_bpf.h'
old=subprocess.check_output(['git','-C',str(W),'show','HEAD^:'+p],text=True);new=(W/p).read_text()
results=[]
for label,s in [('before',old),('after',new)]:
 a=s.index('#define ARM64_SIM_L_LOAD_PTR_AT_INTO');b=s.index('#elif defined(__COMPCERT__)',a)
 c='typedef unsigned char __u8;\n'+s[a:b]+r'''
void *positive(void *p){void *v;ARM64_SIM_L_LOAD_PTR_AT_INTO(v,p,8);return v;}
void *negative(void *p){void *v;ARM64_SIM_L_LOAD_PTR_AT_INTO(v,p,-8);return v;}
void *dynamic(void *p,long o){void *v;ARM64_SIM_L_LOAD_PTR_AT_INTO(v,p,o);return v;}
void *ordering(void **p,void *v,void *w){*p=v;void *r;ARM64_SIM_L_LOAD_PTR_AT_INTO(r,p,0);*p=w;return r;}
'''
 (S/(label+'.c')).write_text(c)
 subprocess.run(['clang-18','-target','bpf','-O2','-c',str(S/(label+'.c')),'-o',str(S/(label+'.o'))],check=True,stdin=subprocess.DEVNULL)
 d=subprocess.check_output(['llvm-objdump-18','-d',str(S/(label+'.o'))],text=True)
 (R/(label+'-pointer-disassembly.txt')).write_text(d)
 instructions=[l.split(':',1)[1].strip() for l in d.splitlines() if re.match(r'\s+[0-9]+:',l)]
 results.append(instructions)
assert results[0]==results[1], 'different pointer-read instruction sequences'
print('4 pointer-read cases passed: identical BPF instructions for positive, negative and variable offsets and aliased read/store ordering')
(R/'pointer-input-check.json').write_text(json.dumps(dict(cases=4,instructions_identical=True,instruction_slots=len(results[0])),indent=2)+'\n')
