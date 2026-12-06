from pathlib import Path
import subprocess,json,hashlib,re,collections
root=Path('/var/tmp/kprog-worktrees/kprog-aframe192');raw=Path('/workspaces/kprog-raw/aframe192');scratch=Path('/var/tmp/kprog-tmp/aframe192')
parent=subprocess.check_output(['git','show','1e89d8530f:kprog/arm64/arm64_sim_local_bpf.h'],cwd=root,text=True,stdin=subprocess.DEVNULL)
candidate=(root/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
prefix=r'''
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef unsigned long long __u64;typedef long long __s64;typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_SP 32U
#define ARM64_WIDTH_32 4U
#define ARM64_WIDTH_64 8U
#define ARM64_SIM_TAG_STACK 4U
#define ARM64_SIM_TAG_SCALAR 0U
#define KPROG_ARM64_GPR_COUNT 31U
#define KPROG_ARM64_GPR_CELL(REG) ((__u8)(REG))
#define KPROG_ARM64_REG_WRITABLE(REG) ((REG)!=18)
#define KPROG_ARM64_WRITE_ARM(X) (X)
#define KPROG_ARM64_WRITE_ARM_NARROW 1
#define KPROG_ARM64_APPLY_WIDTH(V,W) ((W)==4?(__u64)(__u32)(V):(__u64)(V))
#define ARM64_SIM_L_STACK_BASE_INTO(OUT) ((OUT)=0x100000ULL)
#define ARM64_SIM_L_MATERIALIZE_INTO(OUT,V,T) ((OUT)=(V)+((T)==4?0x100000ULL:0))
#define ARM64_SIM_L_STACK_RELEASE(OLD) do {release_old=(OLD);release_new=__a64_sp;releases++;}while(0)
union cell {__u64 x;void *ptr;};
static union cell cells[31];static __u8 tags[31];
static union cell *__a64_cells[31];static __u8 *__a64_tag_cells[31];
static __s64 __a64_sp,release_old,release_new;static unsigned releases,calls,stage;
static __u64 regexpr(__u64 r){calls++;stage=stage*10+1;__a64_sp+=7;return r;}
static __u64 valexpr(__u64 v){stage=stage*10+2;__a64_sp+=11;return v;}
static __u8 tagexpr(__u8 t){stage=stage*10+3;__a64_sp+=13;return t;}
'''
body=r'''
static void init(void){__a64_sp=-64;release_old=release_new=0;releases=calls=stage=0;for(unsigned i=0;i<31;i++){cells[i].x=0x123456789ULL+i;tags[i]=i;__a64_cells[i]=&cells[i];__a64_tag_cells[i]=&tags[i];}}
static void dump(void){__u64 h=0;for(unsigned i=0;i<31;i++)h=h*131+cells[i].x+tags[i];printf("%llu %lld %lld %lld %u %u %u\n",h,__a64_sp,release_old,release_new,releases,calls,stage);}
#define CHECK(R,V,W,T) do {init();ARM64_SIM_L_WRITE_REG_WIDTH(R,valexpr(V),W);dump();init();ARM64_SIM_L_WRITE_REG_PTR_TAG(R,(void *)(long)valexpr(V),tagexpr(T));dump();}while(0)
static void dynamic(__u64 r,__u64 v,unsigned w,unsigned t){CHECK(r,v,w,t);CHECK(regexpr(r),v,w,t);}
int main(void){for(unsigned v=0;v<4;v++)for(unsigned w=4;w<=8;w+=4)for(unsigned t=0;t<=4;t+=4){__u64 value=(__u64[]){0,0x100010,0x123456789ULL,~0ULL}[v];
CONSTANTS
for(__u64 r=0;r<34;r++)dynamic(r,value,w,t);dynamic(~0ULL,value,w,t);dynamic(1ULL<<63,value,w,t);
}}
'''.replace('CONSTANTS','\n'.join(f'CHECK({r},value,w,t);' for r in [*range(34),'~0ULL','1ULL<<63']))
results={}
for name,text in [('parent',parent),('candidate',candidate)]:
 start=text.index('#define ARM64_SIM_L_WRITE_REG_INDEX' if name=='candidate' else '#define ARM64_SIM_L_WRITE_REG_WIDTH(')
 macros=text[start:text.index('#define ARM64_SIM_L_WRITE_REG_MAP_PTR',start)]
 source=scratch/(name+'-write.c');source.write_text(prefix+macros+body)
 results[name]={}
 for opt in [0,2]:
  exe=scratch/(name+'-write'+str(opt));log=raw/(name+'-unit'+str(opt)+'.log')
  with log.open('w') as f:subprocess.run(['clang-18',f'-O{opt}',str(source),'-o',str(exe)],stdin=subprocess.DEVNULL,stdout=f,stderr=f,check=True)
  out=subprocess.check_output([str(exe)],stdin=subprocess.DEVNULL)
  results[name]['O'+str(opt)]={'cases':len(out.splitlines()),'sha256':hashlib.sha256(out).hexdigest()}
 ir=scratch/(name+'-write.ll');subprocess.run(['clang-18','-O2','-Xclang','-disable-llvm-passes','-emit-llvm','-S',str(source),'-o',str(ir)],stdin=subprocess.DEVNULL,check=True,capture_output=True)
 ops=collections.Counter(re.findall(r'^  (?:%[^=]+ = )?([a-z]+) ',ir.read_text(),re.M));results[name]['frontend']={'instructions':sum(ops.values()),'allocations':ops['alloca']}
assert len({results[n]['O'+str(o)]['sha256'] for n in results for o in [0,2]})==1
(raw/'write-unit.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
