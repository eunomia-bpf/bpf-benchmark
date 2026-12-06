from pathlib import Path
import subprocess,json,re,hashlib,collections
root=Path('/var/tmp/kprog-worktrees/kprog-aframe215'); raw=Path('/workspaces/kprog-raw/aframe215');tmp=Path('/var/tmp/kprog-tmp/aframe215')
parent=subprocess.check_output(['git','show','fd92be3c11^:kprog/verifier_range_shaping.h'],cwd=root,stdin=subprocess.DEVNULL,text=True)
candidate=(root/'kprog/verifier_range_shaping.h').read_text()
prefix='''
typedef unsigned long long __u64; typedef unsigned int __u32; typedef unsigned char __u8; typedef __u64 arm64_sim_tag_word;
#define ARM64_SIM_STACK_BYTES 1024
#define KPROG_ARM64_STACK_TAG_SLOTS(B) ((B)/8)
'''
body='''
#include <stdio.h>
static __u64 tags[ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/8];
#define __a64_stack_tag ((__u8 *)tags)
static unsigned stage;
static unsigned effect(unsigned x,unsigned s){stage=stage*10+s;return x;}
__attribute__((noinline)) static void dynamic(unsigned i,unsigned t){ARM64_SIM_L_TAG_SET(effect(i,1),effect(t,2));}
static void constant(unsigned t){ARM64_SIM_L_TAG_SET(24,t);ARM64_SIM_L_TAG_SET(9,t);ARM64_SIM_L_TAG_SET(20,t);ARM64_SIM_L_TAG_SET(127,t);}
int main(void){unsigned cases=0;__u64 h=0;for(unsigned seed=0;seed<4;seed++)for(unsigned i=0;i<160;i++)for(unsigned t=0;t<256;t++){
for(unsigned w=0;w<sizeof(tags)/8;w++)tags[w]=0x123456789abcdef0ULL*(seed+1+w);stage=0;dynamic(i,t);
if(stage!=12)return 1;for(unsigned w=0;w<sizeof(tags)/8;w++)h=(h^tags[w])*1099511628211ULL;
constant(t);for(unsigned w=0;w<sizeof(tags)/8;w++)h=(h^tags[w])*1099511628211ULL;cases++;}printf("%u %llu\\n",cases,h);}
'''
bpfbody='''
__u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)] __attribute__((section(".bss")));
int dynamic(__u32 i,__u8 t){ARM64_SIM_L_TAG_SET(i,t);return 0;}
int constant(__u8 t){ARM64_SIM_L_TAG_SET(24,t);ARM64_SIM_L_TAG_SET(9,t);ARM64_SIM_L_TAG_SET(20,t);ARM64_SIM_L_TAG_SET(127,t);return 0;}
'''
results={}
for n,s in [('parent',parent),('candidate',candidate)]:
 macros=s[s.index('#define ARM64_SIM_L_TAG_EXTRA_WORD'):s.index('/* Architectural bytes')]
 # Portable expansion of the existing BPF zero-mask asm for host execution.
 host=macros.replace('asm volatile("%0 >>= 63\\n\\t%0 += -1" : "+r"(OUTPUT));','(OUTPUT) = ((OUTPUT) >> 63) - 1ULL;')
 src=tmp/'focused.c';src.write_text(prefix+host+body);(tmp/'host.c').write_text(prefix+host+body);results[n]={}
 for o in [0,2]:
  exe=tmp/'focused'
  if n=='candidate':
   pp=tmp/'focused.i';subprocess.run(['clang-18',f'-O{o}','-E',str(src),'-o',str(pp)],check=True,stdin=subprocess.DEVNULL,capture_output=True);src=pp
  subprocess.run(['clang-18',f'-O{o}',str(src),'-o',str(exe)],check=True,stdin=subprocess.DEVNULL,capture_output=True)
  out=subprocess.check_output([str(exe)],stdin=subprocess.DEVNULL).decode().strip();results[n]['O'+str(o)]=out
 src=tmp/'focused.c';src.write_text(prefix+macros+bpfbody);obj=tmp/(n+'.o')
 if n=='candidate':
  pp=tmp/'focused.i';subprocess.run(['clang-18','-target','bpf','-O2','-g','-E',str(src),'-o',str(pp)],check=True,stdin=subprocess.DEVNULL,capture_output=True);src=pp
 subprocess.run(['clang-18','-target','bpf','-O2','-g','-c',str(src),'-o',str(obj)],check=True,stdin=subprocess.DEVNULL,capture_output=True)
 btf=tmp/(n+'.btf');subprocess.run(['llvm-objcopy-18','--dump-section','.BTF='+str(btf),str(obj)],check=True,stdin=subprocess.DEVNULL,capture_output=True)
 dis=subprocess.check_output(['llvm-objdump-18','-d',str(obj)],stdin=subprocess.DEVNULL).splitlines()[2:]
 results[n]['btf']={'sha256':hashlib.sha256(btf.read_bytes()).hexdigest(),'bytes':btf.stat().st_size}
 results[n]['instructions_sha256']=hashlib.sha256(b'\n'.join(dis)).hexdigest()
 ir=tmp/(n+'.ll');subprocess.run(['clang-18','-target','bpf','-O2','-Xclang','-disable-llvm-passes','-emit-llvm','-S',str(src),'-o',str(ir)],check=True,stdin=subprocess.DEVNULL,capture_output=True)
 ops=collections.Counter(re.findall(r'^  (?:%[^=]+ = )?([a-z]+) ',ir.read_text(),re.M));results[n]['frontend']={'instructions':sum(ops.values()),'allocations':ops['alloca']}
assert len({results[n]['O'+str(o)] for n in ['parent','candidate'] for o in [0,2]})==1,results
results['btf_equal']=results['parent']['btf']==results['candidate']['btf']
(raw/'tag-unit.json').write_text(json.dumps(results,indent=2)+'\n');print('focused cases per build: '+results['candidate']['O0']+'; BTF exact: '+str(results['btf_equal']))
