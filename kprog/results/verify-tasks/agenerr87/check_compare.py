from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr87');R=Path('/workspaces/kprog-raw/agenerr87');S=Path('/var/tmp/kprog-tmp/agenerr87/check');S.mkdir(parents=True,exist_ok=True)
h=(W/'kprog/verifier_range_shaping.h').read_text();start=h.index('#define ARM64_SIM_A64_CMP_BRANCH_AFTER(');macro=h[start:].split('\n\n',1)[0]
prefix=r"""#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef int64_t __s64;typedef int32_t __s32;typedef uint8_t __u8;
enum { ARM64_WIDTH_32=32, ARM64_WIDTH_64=64,ARM64_COND_EQ,ARM64_COND_NE,ARM64_COND_CC,ARM64_COND_GE,ARM64_COND_LT,ARM64_COND_LE,ARM64_COND_HI,ARM64_COND_CS,ARM64_COND_LS };
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() __builtin_trap()
#define ARM64_SIM_L_READ_REG(R) regs[R]
#define KPROG_ARM64_FLAG_RHS(OP,IMM,MOD) (IMM)
#define ARM64_SIM_L_MOD_VALUE(...) 0
#define ARM64_SIM_L_MOD(AUX) 0
#define ARM64_SIM_L_SHIFT(AUX) 0
#define KPROG_ARM64_WIDTH_MASK(W) ((W)==32?0xffffffffULL:~0ULL)
#define KPROG_ARM64_WIDTH_SIGN_MASK(W) (1ULL<<((W)-1))
#include "FLAGS_HEADER"
#define ARM64_SIM_L_SET_SUB_FLAGS(A,B,W) KPROG_ARM64_SET_SUB_FLAGS(n,z,c,v,A,B,W)
""".replace('FLAGS_HEADER',str(W/'kprog/formal/generated/arm64_flags.h'))
main=r"""
static int check(__u64 lhs,__u64 rhs,int width,int cond,int move_dst) {
 __u64 regs[3]={lhs,rhs,0x1234},expected[3];memcpy(expected,regs,sizeof regs);expected[move_dst]=expected[2];
 int n,z,c,v,taken=0;
 ARM64_SIM_A64_CMP_BRANCH_AFTER(0,0,1,width,0,rhs,cond,yes, regs[move_dst]=regs[2]);
 goto done;
yes:taken=1;
done:;
 __u64 mask=width==32?0xffffffffULL:~0ULL,a=lhs&mask,b=rhs&mask,d=(a-b)&mask,sign=1ULL<<(width-1);
 if(memcmp(regs,expected,sizeof regs)||n!=!!(d&sign)||z!=(d==0)||c!=(a>=b)||v!=!!((a^b)&(a^d)&sign))return 1;
 if(taken!=(cond==ARM64_COND_EQ?(a==b):(a!=b)))return 2;
 return 0;
}
int main(void) { unsigned long cases=0;__u64 edge[]={0,1,16383,16384,16385,0x7fffffff,0x80000000,0xffffffff,0x100000000,0x8000000000000000ULL,~0ULL};
 for(unsigned w=32;w<=64;w+=32)for(int c=ARM64_COND_EQ;c<=ARM64_COND_NE;c++)for(int m=0;m<3;m++) {
  for(unsigned i=0;i<=16385;i++){if(check(i,16384,w,c,m))return 1;cases++;}
  for(unsigned i=0;i<sizeof edge/sizeof *edge;i++)for(unsigned j=0;j<sizeof edge/sizeof *edge;j++){if(check(edge[i],edge[j],w,c,m))return 2;cases++;}
 }
 printf("{\"status\":\"passed\",\"cases\":%lu,\"checks\":[\"EQ and NE\",\"32 and 64 bit flags\",\"operand capture before aliased move\",\"exact register effects\",\"capacity positions and boundary values\"]}\n",cases);
}
"""
(S/'check.c').write_text(prefix+macro+main)
p=subprocess.run(['clang-18','-O2',str(S/'check.c'),'-o',str(S/'check')],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0,p.stderr
p=subprocess.run([str(S/'check')],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True);result=json.loads(p.stdout);(R/'compare-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
