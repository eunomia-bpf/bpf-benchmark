from pathlib import Path
import subprocess,hashlib,json,re,collections
root=Path('/var/tmp/kprog-worktrees/kprog-aframe196');raw=Path('/workspaces/kprog-raw/aframe196/compact');scratch=Path('/var/tmp/kprog-tmp/aframe196/compact')
parent=subprocess.check_output(['git','show','ec8c1f8ac7:kprog/arm64/arm64_sim_local_bpf.h'],cwd=root,text=True,stdin=subprocess.DEVNULL)
candidate=(root/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
prefix='''
#include <stdio.h>
typedef unsigned long long __u64;typedef long long __s64;typedef unsigned int __u32;typedef unsigned char __u8;
#define ARM64_WIDTH_64 8
#define ARM64_SIM_L_MOD(AUX) ((AUX)&255)
#define ARM64_SIM_L_SHIFT(AUX) (((AUX)>>8)&255)
'''
for name in ['arm64_mem_prepost.h','arm64_mem_index.h','arm64_mem_index_value.h','arm64_mem_offset.h']:
 prefix+=(root/'kprog/formal/generated'/name).read_text()+'\n'
prefix+='''
static __u64 input;static unsigned calls,stage;static __u64 args;
static __u64 modify(__u64 i,__u64 m,__u64 s,__u64 w){calls++;stage=stage*10+4;args=i+(m<<8)+(s<<16)+(w<<24);return input+args;}
#define ARM64_SIM_L_MOD_VALUE(I,M,S,W) modify(I,M,S,W)
#define ARM64_SIM_L_MOD_VALUE_INTO(O,I,M,S,W) ((O)=modify(I,M,S,W))
static __u64 effect(__u64 v,unsigned n){stage=stage*10+n;return v;}
'''
body='''
static void dump(__s64 v){printf("%lld %u %u %llu\\n",v,calls,stage,args);calls=stage=0;args=0;}
#define CASE(A,I,V) do {__s64 out;ARM64_SIM_L_MEM_BASE_OFF_INTO(out,A,I,V);dump(out);dump(ARM64_SIM_L_MEM_BASE_OFF(A,I,V));}while(0)
__attribute__((noinline)) static void dynamic(__u64 a,__u64 i,__u64 v){CASE(a,i,v);CASE(effect(a,3),effect(i,1),effect(v,2));}
int main(void){for(unsigned k=0;k<4;k++){input=(__u64[]){0,1,~0ULL,0x8000000000000000ULL}[k];
'''
for flags in range(4):
 for mod in [0,1,7,10]:
  for shift in [0,31,63]:
   for index in [0,30,255]:
    for imm in ['0ULL','1ULL','~0ULL','0x8000000000000000ULL']:
     a=(flags<<24)|(shift<<8)|mod
     body+=f'CASE({a}U,{index}U,{imm});dynamic({a}U,{index}U,{imm});\n'
body+='}}\n'
results={}
for n,text in [('parent',parent),('candidate',candidate)]:
 a=text.index('#define ARM64_SIM_L_MEM_BASE_OFF_INTO');b=text.index('\n\n',text.index('#define ARM64_SIM_L_MEM_BASE_OFF(AUX',a))
 src=scratch/(n+'-offset.c');src.write_text(prefix+text[a:b]+body);results[n]={}
 for opt in [0,2]:
  exe=scratch/(n+'-O'+str(opt))
  with (raw/(n+'-O'+str(opt)+'.log')).open('w') as log:subprocess.run(['clang-18',f'-O{opt}',str(src),'-o',str(exe)],stdout=log,stderr=log,stdin=subprocess.DEVNULL,check=True)
  out=subprocess.check_output([str(exe)],stdin=subprocess.DEVNULL);results[n]['O'+str(opt)]={'cases':len(out.splitlines()),'sha256':hashlib.sha256(out).hexdigest()}
 ir=scratch/(n+'-offset.ll');subprocess.run(['clang-18','-O2','-Xclang','-disable-llvm-passes','-emit-llvm','-S',str(src),'-o',str(ir)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 ops=collections.Counter(re.findall(r'^  (?:%[^=]+ = )?([a-z]+) ',ir.read_text(),re.M));results[n]['frontend']={'instructions':sum(ops.values()),'allocations':ops['alloca']}
assert len({results[n]['O'+str(o)]['sha256'] for n in results for o in [0,2]})==1,results
(raw/'offset-unit.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
