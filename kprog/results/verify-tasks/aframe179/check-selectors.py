from pathlib import Path
import subprocess,json,hashlib
root=Path('/var/tmp/kprog-worktrees/kprog-aframe179');raw=Path('/workspaces/kprog-raw/aframe179');scratch=Path('/var/tmp/kprog-tmp/aframe179/unit');scratch.mkdir(parents=True,exist_ok=True)
base=subprocess.check_output(['git','show','32fe2fd332:kprog/arm64/arm64_sim_local_bpf.h'],cwd=root,text=True,stdin=subprocess.DEVNULL)
candidate=(root/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
prefix=r'''
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32; typedef uint8_t __u8;
#define ARM64_SP 31U
#define ARM64_WIDTH_32 4U
#define ARM64_WIDTH_64 8U
#define ARM64_SIM_TAG_SCALAR 0U
#define ARM64_SIM_TAG_STACK 1U
#define KPROG_ARM64_GPR_COUNT 31U
#define KPROG_ARM64_GPR_CELL(R) ((uint8_t)(R))
#define KPROG_ARM64_REG_WRITABLE(R) ((R)<31U)
#define KPROG_ARM64_WRITE_ARM(B) (B)
#define KPROG_ARM64_WRITE_ARM_NARROW 1
#define KPROG_ARM64_APPLY_WIDTH(V,W) ((W)==4U?(__u64)(__u32)(V):(__u64)(V))
#define ARM64_SIM_L_STACK_BASE_INTO(O) do {(O)=4096ULL;}while(0)
#define ARM64_SIM_L_MATERIALIZE_INTO(O,V,T) do {(O)=(V)+((T)==1U?4096ULL:0ULL);}while(0)
#define ARM64_SIM_L_STACK_RELEASE(O) do {releases++;(void)(O);}while(0)
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE (-1)
union cell {__u64 x; void *ptr;};
static unsigned calls, selected;
static unsigned next_reg(void) {calls++;return selected;}
'''
body=r'''
int main(void) {
 for(selected=0;selected<34;selected++) for(unsigned width=4;width<=8;width+=4) for(unsigned tag=0;tag<3;tag++) {
 union cell regs[31]; union cell *__a64_cells[31]; __u8 tags[31], *__a64_tag_cells[31];
 for(unsigned i=0;i<31;i++){regs[i].x=0x100000000ULL+i;tags[i]=tag;__a64_cells[i]=&regs[i];__a64_tag_cells[i]=&tags[i];}
 __s64 __a64_sp=16; unsigned releases=0; __u64 raw;void *ptr;__u32 rt;
 calls=0;ARM64_SIM_L_READ_REG_RAW_INTO(raw,next_reg());assert(calls==1);
 calls=0;ARM64_SIM_L_READ_REG_PTR_INTO(ptr,next_reg());assert(calls==1);
 calls=0;ARM64_SIM_L_REG_TAG_INTO(rt,next_reg());assert(calls==1);
 printf("%u %u %u %llu %llu %u ",selected,width,tag,(unsigned long long)raw,(unsigned long long)(uintptr_t)ptr,rt);
 calls=0;ARM64_SIM_L_WRITE_REG_WIDTH(next_reg(),0x123456789ULL,width);assert(calls==2);
 calls=0;ARM64_SIM_L_WRITE_REG_PTR_TAG(next_reg(),(void*)0x12345000ULL,tag);assert(calls==2);
 ARM64_SIM_L_WRITE_REG_WIDTH(3U,0xabcdef001ULL,width);
 ARM64_SIM_L_WRITE_REG_PTR_TAG(31U,(void*)32ULL,1U);
 ARM64_SIM_L_WRITE_REG_WIDTH(32U,99,8U);
 ARM64_SIM_L_READ_REG_RAW_INTO(raw,3U);ARM64_SIM_L_READ_REG_PTR_INTO(ptr,31U);ARM64_SIM_L_REG_TAG_INTO(rt,32U);
 printf("%llu %llu %u %lld %u %llu %u\n",(unsigned long long)raw,(unsigned long long)(uintptr_t)ptr,rt,(long long)__a64_sp,releases,(unsigned long long)regs[0].x,tags[0]);
 }
}
'''
results={}
for name,text,defs in [('baseline',base,[]),('candidate',candidate,[]),('standard-c',candidate,['-D__COMPCERT__'])]:
 start=text.index('#define ARM64_SIM_L_READ_REG_RAW_INTO')
 if name!='baseline':start=text.index('/* Keep decoded register constants')
 macros=text[start:text.index('#define ARM64_SIM_L_WRITE_REG_MAP_PTR')]
 src=scratch/(name+'.c');src.write_text(prefix+macros+body)
 exe=scratch/name
 cp=subprocess.run(['clang-18','-O0',*defs,str(src),'-o',str(exe)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (raw/(name+'-unit.log')).write_text(cp.stderr);cp.check_returncode()
 out=subprocess.check_output([str(exe)],stdin=subprocess.DEVNULL)
 results[name]=dict(cases=len(out.splitlines()),sha256=hashlib.sha256(out).hexdigest())
assert len({v['sha256'] for v in results.values()})==1
(raw/'unit.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results))
