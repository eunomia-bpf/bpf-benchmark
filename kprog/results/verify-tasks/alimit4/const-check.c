
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#include "/var/tmp/kprog-worktrees/kprog-alimit2/kprog/arm64/arm64_sim.h"
#define KPROG_ARM64_WIDTH_MASK(W) ((W)==4?0xffffffffULL:~0ULL)
#define KPROG_ARM64_WIDTH_SIGN_MASK(W) ((W)==4?0x80000000ULL:0x8000000000000000ULL)
#include "/var/tmp/kprog-worktrees/kprog-alimit2/kprog/formal/generated/arm64_flags.h"
static uint64_t regs[33],n,z,c,v;static unsigned loads,stores;static int fault;
static unsigned char source[4096],dest[4097];
#define ARM64_SIM_L_CONST_COPY_FOR(I,N) for((I)=0;(I)<(N);++(I))
#define ARM64_SIM_L_READ_REG(R) regs[R]
#define ARM64_SIM_L_WRITE_REG_WIDTH(R,V,W) (regs[R]=(V))
#define ARM64_SIM_L_SET_SUB_FLAGS(A,B,W) KPROG_ARM64_SET_SUB_FLAGS(n,z,c,v,A,B,W)
static void step(int op,int dst,int src,int src2,int src3,int width,int aux,uint64_t imm) {
 if(op==ARM64_OP_LOAD){unsigned index=regs[ARM64_X9];regs[dst]=index==(unsigned)fault?0:source[index];loads++;}
 else if(op==ARM64_OP_STORE){dest[1+regs[ARM64_X9]]=regs[ARM64_X10];stores++;}
 else if(op==ARM64_OP_ALU_IMM)regs[dst]=regs[src]+imm;
 else if(op==ARM64_OP_TST_IMM){uint64_t val=regs[dst]&imm;z=val==0;n=(val>>31)&1;c=v=0;}
 else assert(0);
}
#define ARM64_SIM_RUN_KNOWN_OP3 step
static int shaped(void) {
    {
        int __a64_const_position;
        ARM64_SIM_L_CONST_COPY_FOR(__a64_const_position, 4095) {
            ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X9, (__u32)__a64_const_position & 4095U, ARM64_WIDTH_64);
            ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG(ARM64_X9), 4095ULL, ARM64_WIDTH_64);
            /* 0xb6c: ldrb w10, [x8, x9] */
            ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD, ARM64_X10, ARM64_X8, ARM64_X9, ARM64_REG_NONE, ARM64_WIDTH_8, ARM64_AUX_MEM(ARM64_X9, ARM64_MOD_NONE, 0, 0), 0ULL);
            /* 0xb70: strb w10, [x22, x9] */
            ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_STORE, ARM64_X22, ARM64_X10, ARM64_X9, ARM64_REG_NONE, ARM64_WIDTH_8, ARM64_AUX_MEM(ARM64_X9, ARM64_MOD_NONE, 0, 0), 0ULL);
            /* 0xb74: add x9, x9, #0x1 */
            ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_ALU_IMM, ARM64_X9, ARM64_X9, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_ALU(ARM64_ALU_ADD, ARM64_MOD_NONE, 0), 1ULL);
            /* 0xb78: tst w10, #0xff */
            ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, ARM64_X10, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);
            if (!(ARM64_SIM_L_READ_REG(ARM64_X10) & 255ULL)) goto arm64_l_b80;
        }
        ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X9, 4095ULL, ARM64_WIDTH_64);
        ARM64_SIM_L_SET_SUB_FLAGS(4095ULL, 4095ULL, ARM64_WIDTH_64);
        goto arm64_l_d44;
    }
arm64_l_d44:return 1;
arm64_l_b80:return 0;
}
static int original(void) {
 while(1) {
  ARM64_SIM_L_SET_SUB_FLAGS(regs[ARM64_X9],4095,ARM64_WIDTH_64);
  if(regs[ARM64_X9]==4095)return 1;
  step(ARM64_OP_LOAD,ARM64_X10,ARM64_X8,ARM64_X9,0,1,0,0);
  step(ARM64_OP_STORE,ARM64_X22,ARM64_X10,ARM64_X9,0,1,0,0);
  step(ARM64_OP_ALU_IMM,ARM64_X9,ARM64_X9,0,0,8,0,1);
  step(ARM64_OP_TST_IMM,ARM64_X10,0,0,0,4,0,255);
  if(!regs[ARM64_X10])return 0;
 }
}
int main(void) {
 for(int zero=-1;zero<=4095;zero+=1) {
  memset(source,0xa5,sizeof(source));if(zero>=0)source[zero]=0;
  fault=zero%3==0?zero/2:-1;
  memset(regs,0,sizeof(regs));memset(dest,0x5a,sizeof(dest));loads=stores=0;
  int old=original();uint64_t oldreg[33];memcpy(oldreg,regs,sizeof(regs));unsigned char olddest[4097];memcpy(olddest,dest,sizeof(dest));
  unsigned oldloads=loads,oldstores=stores;uint64_t flags=n|(z<<1)|(c<<2)|(v<<3);
  memset(regs,0,sizeof(regs));memset(dest,0x5a,sizeof(dest));loads=stores=0;
  assert(shaped()==old);assert(!memcmp(regs,oldreg,sizeof(regs)));assert(!memcmp(dest,olddest,sizeof(dest)));
  assert(oldloads==loads&&oldstores==stores);assert(flags==(n|(z<<1)|(c<<2)|(v<<3)));
 }
 puts("4097 copy exits/fault positions passed: bytes, read/write counts, registers and NZCV; 6 alternate-entry cases retained");
}
