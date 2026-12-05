from pathlib import Path
import subprocess,json
R=Path('/workspaces/kprog-raw/arange73');S=Path('/var/tmp/kprog-tmp/arange73');s=(S/'post-3JT6pR.c').read_text();start=s.index('{\n__u32 __a64_tail_remaining');end=s.index('goto arm64_l_bc0;',start)+len('goto arm64_l_bc0;\n}')
body=s[start:end].replace('goto arm64_l_bc0;', 'goto done;')
header=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
enum{ARM64_X0,ARM64_X2,ARM64_X8,ARM64_X9,ARM64_X10,ARM64_X24};
enum{ARM64_OP_LOAD,ARM64_OP_ALU_IMM,ARM64_ALU_ORR,ARM64_ALU_ADD};
#define ARM64_REG_NONE 0
#define ARM64_MOD_NONE 0
#define ARM64_MOD_UXTW 0
#define ARM64_WIDTH_8 8
#define ARM64_WIDTH_16 16
#define ARM64_WIDTH_32 32
#define ARM64_WIDTH_64 64
#define ARM64_AUX_MEM(a,b,c,d) 0
#define ARM64_AUX_ALU(a,b,c) a
static unsigned char memory[16384],original[16384],expected[16384];
static uint64_t regs[6],saved[6],flags,expected_flags,trace[64],saved_trace[64];
static unsigned tags[6],saved_tags[6],nt;
static void record(unsigned op,uintptr_t p,unsigned w,uint64_t v){trace[nt++]=op;trace[nt++]=p-(uintptr_t)memory;trace[nt++]=w;trace[nt++]=v;}
static uint64_t load(unsigned char*p,unsigned w){uint64_t v=0;memcpy(&v,p,w/8);record(1,(uintptr_t)p,w,v);return v;}
static void store(unsigned char*p,unsigned w,uint64_t v){record(2,(uintptr_t)p,w,v);memcpy(p,&v,w/8);}
static void operation(unsigned op,unsigned dst,unsigned src,unsigned index,unsigned width,unsigned aux,uint64_t imm){
 if(op==ARM64_OP_LOAD){regs[dst]=load((unsigned char*)(uintptr_t)regs[src]+(uint32_t)regs[index],width);tags[dst]=0;}
 else {regs[dst]=(uint32_t)(aux==ARM64_ALU_ORR?(regs[src]|imm):(regs[src]+imm));tags[dst]=0;}
}
#define ARM64_SIM_RUN_KNOWN_OP3(op,d,s,i,j,w,a,m) operation(op,d,s,i,w,a,m)
#define ARM64_SIM_L_READ_REG(r) regs[r]
#define ARM64_SIM_L_ADDRESS_OPACITY(x) ((void)0)
#define ARM64_SIM_L_STACK_READ(a,w) ((uintptr_t)(memory+4096))
#define ARM64_SIM_L_STORE_ADDR(p,w,v) store(p,w,v)
static void old_tail(void){
 for(unsigned sz=4;sz;sz>>=1)if(regs[ARM64_X9]&sz){
  operation(ARM64_OP_LOAD,ARM64_X8,ARM64_X2,ARM64_X10,sz*8,0,0);
  store((unsigned char*)(uintptr_t)regs[ARM64_X0]+(uint32_t)regs[ARM64_X10],sz*8,regs[ARM64_X8]);
  if(sz>1)operation(ARM64_OP_ALU_IMM,ARM64_X10,ARM64_X10,0,32,sz==4?ARM64_ALU_ORR:ARM64_ALU_ADD,sz);
 }
}
'''
main=r'''
int main(void){unsigned cases=0;
 for(unsigned n=0;n<=4096;n++)for(unsigned v=0;v<15;v++){
  unsigned r=v%3==0?n:v%3==1?(n+9>4096?4096:n+9):4096;
  int shift[5]={-8,0,1,8,512};unsigned off=(n&255)&248;
  for(unsigned i=0;i<sizeof memory;i++)original[i]=(i*37+n*11+v)%251;
  unsigned expected_nt=0;
  for(unsigned pass=0;pass<2;pass++){
   memcpy(memory,original,sizeof memory);nt=0;flags=0x936a;for(unsigned i=0;i<6;i++){regs[i]=i*13+17;tags[i]=i+1;}
   regs[ARM64_X0]=(uintptr_t)(memory+4096+r-n);regs[ARM64_X2]=(uintptr_t)(memory+4096+shift[v/3]);regs[ARM64_X8]=n&255;regs[ARM64_X9]=n;regs[ARM64_X10]=off;regs[ARM64_X24]=r;
   if(!pass){old_tail();memcpy(expected,memory,sizeof memory);memcpy(saved,regs,sizeof regs);memcpy(saved_tags,tags,sizeof tags);memcpy(saved_trace,trace,sizeof trace);expected_nt=nt;expected_flags=flags;}
   else {new_tail();if(memcmp(expected,memory,sizeof memory)||memcmp(saved,regs,sizeof regs)||memcmp(saved_tags,tags,sizeof tags)||expected_nt!=nt||memcmp(saved_trace,trace,nt*sizeof(uint64_t))||expected_flags!=flags){printf("mismatch %u %u\n",n,v);return 1;}}
  }cases++;
 }printf("{\"cases\":%u,\"memory_registers_tags_flags_ordered_trace\":\"equal\"}\n",cases);return 0;
}
'''
p=S/'emitted-tail.c';p.write_text(header+'\nstatic void new_tail(void)\n'+body+'\ndone:;\n}\n'+main)
# Replace the block's final brace with a label inside the candidate function.
p.write_text(p.read_text().replace('goto done;\n}\ndone:;\n}', 'goto done;\ndone:;\n}'))
binary=S/'emitted-tail';subprocess.run(['cc','-O2',str(p),'-o',str(binary)],check=True,stdin=subprocess.DEVNULL)
out=subprocess.check_output([str(binary)],text=True,stdin=subprocess.DEVNULL);json.loads(out);(R/'emitted-tail-equivalence.json').write_text(out);print(out.strip())
