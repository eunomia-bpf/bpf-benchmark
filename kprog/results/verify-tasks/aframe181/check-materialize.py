from pathlib import Path
import subprocess,json,hashlib,re,collections
root=Path('/var/tmp/kprog-worktrees/kprog-aframe181');raw=Path('/workspaces/kprog-raw/aframe181');scratch=Path('/var/tmp/kprog-tmp/aframe181');scratch.mkdir(exist_ok=True)
baseline=subprocess.check_output(['git','show','HEAD:kprog/arm64/arm64_sim_local_bpf.h'],cwd=root,text=True,stdin=subprocess.DEVNULL)
candidate=(root/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
prefix=r"""
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_SIM_TAG_STACK 4U
#define ARM64_SIM_TAG_RETURN 10U
static unsigned reads,values,tags;
static __u64 native(unsigned kind) {reads++;return kind?0xfffffffffffffff0ULL:0x8000000000000000ULL;}
#define NATIVE_LAB_INPUT_SP 0
#define NATIVE_LAB_INPUT_RETURN 1
#define NATIVE_LAB_ENTRY_INPUT(K) native(K)
static __u64 value_input(__u64 v) {values++;return v;}
static __u8 tag_input(__u8 t) {tags++;return t;}
"""
body=r"""
__u64 dynamic(__u64 input,__u8 tag,unsigned valid) {
 __u64 __a64_numeric_sp=123,__a64_numeric_return=456;
 unsigned __a64_numeric_sp_valid=valid&1,__a64_numeric_return_valid=(valid>>1)&1;
 __u64 result;reads=values=tags=0;
 ARM64_SIM_L_MATERIALIZE_INTO(result,value_input(input),tag_input(tag));
 assert(values==1&&tags==1);
 __u64 expected=input+(tag==4?(valid&1?123:0x8000000000000000ULL):tag==10?(valid&2?456:0xfffffffffffffff0ULL):0);
 assert(result==expected);assert(reads==((tag==4&&!(valid&1))||(tag==10&&!(valid&2))));
 input=result;ARM64_SIM_L_MATERIALIZE_INTO(input,input,tag);
 assert(input==result+(tag==4?__a64_numeric_sp:tag==10?__a64_numeric_return:0));
 printf("%llu %llu %u %u %u\n",(unsigned long long)result,(unsigned long long)input,reads,__a64_numeric_sp_valid,__a64_numeric_return_valid);return input;
}
int main(void){__u64 v[]={0,1,0xffffffffffffffffULL,0x8000000000000000ULL,0x123456789ULL};for(unsigned t=0;t<256;t++)for(unsigned valid=0;valid<4;valid++)for(unsigned i=0;i<5;i++)dynamic(v[i],t,valid);}
"""
results={}
for name,text in [('baseline',baseline),('candidate',candidate)]:
 macros=text[text.index('#define ARM64_SIM_L_STACK_BASE_INTO'):text.index('#define ARM64_SIM_L_UNMATERIALIZE_INTO')]
 source=scratch/(name+'.c');source.write_text(prefix+macros+body)
 exe=scratch/name
 subprocess.run(['clang-18','-O0',str(source),'-o',str(exe)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 out=subprocess.check_output([str(exe)],stdin=subprocess.DEVNULL)
 ir=scratch/(name+'.ll')
 subprocess.run(['clang-18','-O2','-Xclang','-disable-llvm-passes','-emit-llvm','-S',str(source),'-o',str(ir)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 ops=collections.Counter(re.findall(r'^  (?:%[^=]+ = )?([a-z]+) ',ir.read_text(),re.M))
 results[name]={'cases':len(out.splitlines()),'sha256':hashlib.sha256(out).hexdigest(),'instructions':sum(ops.values()),'allocations':ops['alloca']}
assert results['baseline']['sha256']==results['candidate']['sha256']
(raw/'unit.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
