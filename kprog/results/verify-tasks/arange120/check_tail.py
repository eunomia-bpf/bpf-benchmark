from pathlib import Path
import subprocess,json
R=Path('/workspaces/kprog-raw/arange120');S=Path('/var/tmp/kprog-tmp/arange120')
block=(S/'tail-block.c').read_text()
header=r'''
#include <stdint.h>
#include <assert.h>
#include <string.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
enum {ARM64_X2=2,ARM64_X8=8,ARM64_X9=9,ARM64_X10=10,ARM64_X21=21,ARM64_X24=24,ARM64_X25=25,ARM64_SP=31,ARM64_REG_NONE=32};
enum {ARM64_WIDTH_8=1,ARM64_WIDTH_16=2,ARM64_WIDTH_32=4,ARM64_WIDTH_64=8,ARM64_OP_LOAD=100,ARM64_OP_ALU_IMM,ARM64_OP_CMP_REG};
enum {ARM64_ALU_ORR=10,ARM64_ALU_ADD,ARM64_MOD_NONE,ARM64_MOD_UXTW};
#define ARM64_AUX_MEM(...) 0
#define ARM64_AUX_ALU(OP,...) OP
static uint64_t reg[32];static unsigned tag[32],choice,choices,ne;static unsigned __a64_n,__a64_z,__a64_c,__a64_v;static unsigned char dest[8192];
struct event {uint64_t addr,value;unsigned kind,width,tag;};static struct event ev[12];
static void event(unsigned k,uint64_t a,unsigned w,uint64_t v,unsigned t){ev[ne++]=(struct event){a,v,k,w,t};}
#define ARM64_SIM_L_READ_REG_INTO(O,R) ((O)=reg[R])
#define ARM64_SIM_L_READ_REG_RAW_UNCACHED_INTO(O,R) ((O)=reg[R])
#define ARM64_SIM_L_READ_REG_PTR_UNCACHED_INTO(O,R) ((O)=(void *)(uintptr_t)reg[R])
#define ARM64_SIM_L_REG_TAG_UNCACHED_INTO(O,R) ((O)=tag[R])
#define ARM64_SIM_L_READ_REG_RAW_INTO(O,R) ARM64_SIM_L_READ_REG_RAW_UNCACHED_INTO(O,R)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,R) ARM64_SIM_L_READ_REG_PTR_UNCACHED_INTO(O,R)
#define ARM64_SIM_L_REG_TAG_INTO(O,R) ARM64_SIM_L_REG_TAG_UNCACHED_INTO(O,R)
#define ARM64_SIM_L_READ_REG(R) reg[R]
#define ARM64_SIM_L_ADDRESS_OPACITY(V) ((void)(V))
#define ARM64_SIM_L_STACK_READ(O,W) ((uintptr_t)dest)
#define KPROG_ARM64_MEM_READ_SRC_INTO(O,B,T,W) ((O)=(T))
#define ARM64_SIM_L_STORE_ADDR(A,W,V) event(2,(uintptr_t)(A)-(uintptr_t)dest,W,V,0)
#define ARM64_SIM_L_MEM_WRITE_AT(B,O,W,V,T) event(3,O,W,V,T)
static void op(unsigned o,unsigned d,unsigned s,unsigned s2,unsigned w,unsigned aux,uint64_t imm){
 if(o==ARM64_OP_LOAD){unsigned fault=(choice>>choices++)&1U;uint64_t a=reg[s]+(uint32_t)reg[s2];reg[d]=0;if(!fault){reg[d]=(a^w)&(w==8?UINT64_MAX:((1ULL<<(w*8))-1));event(1,a,w,reg[d],tag[s]);}tag[d]=0;}
 else if(o==ARM64_OP_ALU_IMM){reg[d]=aux==ARM64_ALU_ORR?((uint32_t)reg[s]|imm):(uint32_t)(reg[s]+imm);tag[d]=0;}
 else {uint32_t a=reg[d],b=reg[s],r=a-b;__a64_z=a==b;__a64_c=a>=b;__a64_n=r>>31;__a64_v=((a^b)&(a^r))>>31;}
}
#define ARM64_SIM_RUN_KNOWN_OP3(O,D,S,S2,S3,W,A,I) op(O,D,S,S2,W,A,I)
static unsigned reference(unsigned origin){
 for(unsigned w=4;w;w>>=1)if((reg[9]&w)!=0){op(ARM64_OP_LOAD,8,2,10,w,0,0);event(2,origin+(uint32_t)reg[10],w,reg[8],0);if(w>1)op(ARM64_OP_ALU_IMM,10,10,0,4,w==4?ARM64_ALU_ORR:ARM64_ALU_ADD,w);}
 op(ARM64_OP_CMP_REG,24,21,0,4,0,0);event(3,160,8,reg[25],tag[25]);return __a64_c==0||__a64_z!=0;
}
static unsigned candidate(unsigned __a64_copy_origin)
'''
# Existing emitted tail ends with its enclosing brace. Add route labels inside function.
code=header+'{\n'+block+'\narm64_l_c44_inline:return 1;\narm64_l_bcc:return 0;\n}\n'
code+=r'''
int main(void){unsigned long cases=0;for(unsigned n=0;n<256;n++)for(unsigned t=0;t<16;t++)for(choice=0;choice<8;choice++)for(unsigned rel=0;rel<3;rel++){
 uint64_t initial[32]={0},expected[32];unsigned tags[32]={0},expected_tags[32];struct event expected_ev[12];
 initial[2]=UINT64_MAX-127;initial[8]=99;initial[9]=n;initial[10]=n&248U;initial[24]=100+(rel==2);initial[21]=100+(rel==0);initial[25]=UINT64_MAX-n;tags[2]=t;tags[25]=t;
 memcpy(reg,initial,sizeof reg);memcpy(tag,tags,sizeof tag);memset(ev,0,sizeof ev);ne=choices=0;unsigned route=reference(17),count=ne,nchoices=choices,flags=(__a64_n<<3)|(__a64_z<<2)|(__a64_c<<1)|__a64_v;memcpy(expected,reg,sizeof reg);memcpy(expected_tags,tag,sizeof tag);memcpy(expected_ev,ev,sizeof ev);
 memcpy(reg,initial,sizeof reg);memcpy(tag,tags,sizeof tag);memset(ev,0,sizeof ev);ne=choices=0;assert(candidate(17)==route);assert(count==ne&&nchoices==choices);assert(!memcmp(expected,reg,sizeof reg));assert(!memcmp(expected_tags,tag,sizeof tag));assert(!memcmp(expected_ev,ev,sizeof ev));assert(flags==((__a64_n<<3)|(__a64_z<<2)|(__a64_c<<1)|__a64_v));cases++;
 }printf("%lu emitted-tail cases: ordered memory/tag events, registers, flags, fault choices and outgoing edge agree\n",cases);}
'''
(S/'tail-check.c').write_text(code)
p=subprocess.run(['clang-18','-O2','-Wno-unused-value',str(S/'tail-check.c'),'-o',str(S/'tail-check')],capture_output=True,text=True,stdin=subprocess.DEVNULL)
if p.returncode:raise RuntimeError(p.stderr[:2000])
p=subprocess.run([str(S/'tail-check')],capture_output=True,text=True,stdin=subprocess.DEVNULL)
(R/'tail-check.json').write_text(json.dumps(dict(exit=p.returncode,stdout=p.stdout,stderr=p.stderr,scope='Actual emitted control block with modeled instruction bodies; existing production memory/fault macros are unchanged. Materialization arithmetic is covered by its existing production body, not this harness.'),indent=2)+'\n')
assert p.returncode==0,p.stderr;print(p.stdout.strip())
