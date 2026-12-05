from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-arange80');R=Path('/workspaces/kprog-raw/arange79');T=Path('/var/tmp/kprog-tmp/arange79')
s=(W/'kprog/verifier_range_shaping.h').read_text();start=s.index('#define ARM64_SIM_A64_CMP_BRANCH_AFTER(');end=s.index('\n/*',start);macro=s[start:end]
source=r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint8_t __u8;typedef uint32_t __u32;typedef uint64_t __u64;typedef int32_t __s32;typedef int64_t __s64;
enum {ARM64_WIDTH_32=4,ARM64_WIDTH_64=8};
enum {ARM64_COND_EQ,ARM64_COND_NE,ARM64_COND_CC,ARM64_COND_GE,ARM64_COND_LT,ARM64_COND_LE,ARM64_COND_HI,ARM64_COND_CS,ARM64_COND_LS,ARM64_COND_GT};
static uint64_t regs[2],memory;static unsigned flags,expected_flags,calls,tag,fault;
static void set_flags(uint64_t a,uint64_t b,unsigned width){unsigned shift=width*8-1;uint64_t mask=width==4?UINT32_MAX:UINT64_MAX;a&=mask;b&=mask;uint64_t d=(a-b)&mask;flags=(d>>shift)<<3 | (d==0)<<2 | (a>=b)<<1 | (((a^b)&(a^d))>>shift);}
#define ARM64_SIM_L_READ_REG(r) regs[r]
#define KPROG_ARM64_FLAG_RHS(op,imm,reg) (reg)
#define ARM64_SIM_L_MOD_VALUE(r,m,s,w) regs[r]
#define ARM64_SIM_L_MOD(aux) 0
#define ARM64_SIM_L_SHIFT(aux) 0
#define ARM64_SIM_L_SET_SUB_FLAGS(a,b,w) set_flags(a,b,w)
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() abort()
static void effect(unsigned mode){if(flags!=expected_flags)abort();calls++;memory=regs[0];tag=7;fault=mode&1;regs[mode>>1]=0xabcdef;}
'''
source+=macro+r'''
static int lowered(uint64_t a,uint64_t b,unsigned w,unsigned c,unsigned mode){regs[0]=a;regs[1]=b;calls=tag=fault=0;memory=0;ARM64_SIM_A64_CMP_BRANCH_AFTER(0,0,1,w,0,0,c,taken,effect(mode));return 0;taken:return 1;}
int main(void){uint64_t v[]={0,1,2,6,7,8,255,256,0x7fffffff,0x80000000,0xfffffffe,0xffffffff,0x100000000ULL,0x7fffffffffffffffULL,0x8000000000000000ULL,UINT64_MAX};unsigned cases=0;for(unsigned w=4;w<=8;w+=4)for(unsigned i=0;i<16;i++)for(unsigned j=0;j<16;j++)for(unsigned c=0;c<10;c++)for(unsigned mode=0;mode<4;mode++){uint64_t mask=w==4?UINT32_MAX:UINT64_MAX,a=v[i]&mask,b=v[j]&mask,d=(a-b)&mask;unsigned n=d>>(w*8-1),z=d==0,carry=a>=b,overflow=((a^b)&(a^d))>>(w*8-1);expected_flags=n<<3|z<<2|carry<<1|overflow;int expected=c==ARM64_COND_EQ?z:c==ARM64_COND_NE?!z:c==ARM64_COND_CC?!carry:c==ARM64_COND_GE?n==overflow:c==ARM64_COND_LT?n!=overflow:c==ARM64_COND_LE?z||(n!=overflow):c==ARM64_COND_HI?carry&&!z:c==ARM64_COND_CS?carry:c==ARM64_COND_LS?!carry||z:!z&&(n==overflow);int result=lowered(v[i],v[j],w,c,mode);if(result!=expected||calls!=1||tag!=7||fault!=(mode&1)||memory!=v[i]||flags!=expected_flags)return 1;cases++;}printf("%u\n",cases);return 0;}
'''
p=T/'cmp_store.c';p.write_text(source)
r=subprocess.run(['cc','-O2',str(p),'-o',str(T/'cmp_store')],stdin=subprocess.DEVNULL,capture_output=True,text=True);assert r.returncode==0,r.stderr
r=subprocess.run([str(T/'cmp_store')],stdin=subprocess.DEVNULL,capture_output=True,text=True);assert r.returncode==0,r.stdout+r.stderr
result={'cases':int(r.stdout),'result':'matched','checks':['all supported conditions','32/64-bit overflow boundaries','effect exactly once','flags before effect','writeback aliases','memory tag fault results']}
(R/'cmp-store-equivalence.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
