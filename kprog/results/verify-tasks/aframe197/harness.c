#include <linux/types.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#include "kprog/arm64/arm64_sim.h"
#define __bpf__ 1
#define ARM64_SIM_LOCAL_BPF_H 1
#define ARM64_SIM_L_DEFAULT_READ_FAULT 1
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_MAP_VALUE 1
#define ARM64_SIM_TAG_ABI 2
#define ARM64_SIM_TAG_RODATA_ADDR 3
#define ARM64_SIM_ABI_KIND_RAW 0
#define __a64_sim_abi_kind 1
static __u64 r[32]; static int flag, fast, fail_at;
#define bpf_for(i,a,b) for ((i)=(a); (i)<(b); ++(i))
#define ARM64_SIM_L_UNSPECIFIED() 0
#define ARM64_SIM_L_REG_TAG_INTO(o,n) ((o)= ((n)==8?1:((n)==14&&fast?0:4)))
#define ARM64_SIM_L_REG_TAG(n) ((n)==8?1:((n)==14&&fast?0:4))
#define ARM64_SIM_L_READ_REG(n) r[n]
#define ARM64_SIM_L_READ_REG_PTR(n) ((void*)(uintptr_t)r[n])
#define ARM64_SIM_L_READ_REG_PTR_INTO(o,n) ((o)=ARM64_SIM_L_READ_REG_PTR(n))
#define ARM64_SIM_L_READ_REG_RAW_INTO(o,n) ((o)=r[n])
#define ARM64_SIM_L_WRITE_REG_WIDTH(n,v,w) (r[n]=(w)==ARM64_WIDTH_64?(__u64)(v):(__u32)(v))
static int bpf_probe_read_kernel(void *d,unsigned n,const void*s) {
 if ((uintptr_t)s-r[14]==(unsigned)fail_at) { memset(d,0,n);return -1; }
 memcpy(d,s,n);return 0;
}
#include "kprog/formal/c/VerifierLoopShaping.h"
#define ARM64_SIM_L_SET_SUB_FLAGS(a,b,w) do { __u64 aa=(a),bb=(b),v=aa-bb;flag=((v>>63)<<3)|((aa==bb)<<2)|((aa>=bb)<<1)|((((aa^bb)&(aa^v))>>63)); } while(0)
#define ARM64_SIM_L_EVAL_COND(c) ((flag&4)!=0)
static void operation(unsigned op,unsigned d,unsigned s,unsigned s2,unsigned s3,unsigned w,unsigned aux,__u64 imm) {
 switch(op) {
 case ARM64_OP_CMP_REG:ARM64_SIM_L_SET_SUB_FLAGS(r[d],r[s],w);break;
 case ARM64_OP_ALU_IMM:r[d]=r[s]+imm;break;
 case ARM64_OP_LOAD:r[d]=0;bpf_probe_read_kernel(&r[d],1,(void*)(uintptr_t)(r[s]+r[s2]));break;
 case ARM64_OP_STORE:*(__u8*)(uintptr_t)(r[d]+r[s2])=r[s];break;
 case ARM64_OP_MOV_REG:r[d]=r[s];break;
 case ARM64_OP_TST_IMM:flag=((r[d]&imm)==0)?4:0;break;
 default:abort();
 }
}
#define ARM64_SIM_RUN_KNOWN_OP3 operation
static int lowered(void) {
    {
        int __a64_copy_handled;
        __u64 __a64_copy_result;
        ARM64_SIM_L_COPY_SCALAR8_INTO(__a64_copy_handled, __a64_copy_result, ARM64_X15, ARM64_X14, ARM64_X8);
        if (__a64_copy_handled) {
            __u64 __a64_copy_byte = __a64_copy_result & 255ULL;
            if (__a64_copy_byte) {
                __u64 __a64_copy_count = ARM64_SIM_L_READ_REG(ARM64_X15);
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X16, __a64_copy_count, ARM64_WIDTH_64);
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X17, __a64_copy_count, ARM64_WIDTH_64);
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X18, __a64_copy_byte, ARM64_WIDTH_8);
                ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_count, __a64_copy_count, ARM64_WIDTH_64);
                goto arm64_l_39bc;
            }
            __u64 __a64_copy_count = (__a64_copy_result >> 8) & 4095ULL;
            ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X16, __a64_copy_count, ARM64_WIDTH_64);
            if (__a64_copy_count) {
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X17, __a64_copy_count, ARM64_WIDTH_64);
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X18, 0, ARM64_WIDTH_8);
                ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, ARM64_X18, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);
                goto arm64_l_3864;
            }
            ARM64_SIM_L_SET_SUB_FLAGS(ARM64_SIM_L_READ_REG(ARM64_X15), ARM64_SIM_L_READ_REG(ARM64_X15), ARM64_WIDTH_64);
            goto arm64_l_39bc;
        }
    }
    {
        __u64 __a64_copy_bound = ARM64_SIM_L_READ_REG(ARM64_X15) & 4095ULL;
        ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X15, __a64_copy_bound, ARM64_WIDTH_32);
#if defined(__bpf__) || defined(__BPF__)
        int __a64_copy_iter;
        bpf_for(__a64_copy_iter, 0, __a64_copy_bound) {
            ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X16, (__u32)__a64_copy_iter, ARM64_WIDTH_64);
#else
        while (ARM64_SIM_L_READ_REG(ARM64_X16) < __a64_copy_bound) {
#endif
            ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD, ARM64_X18, ARM64_X14, ARM64_X16, ARM64_REG_NONE, ARM64_WIDTH_8, ARM64_AUX_MEM(ARM64_X16, ARM64_MOD_NONE, 0, 0), 0ULL);
            ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_STORE, ARM64_X8, ARM64_X18, ARM64_X16, ARM64_REG_NONE, ARM64_WIDTH_8, ARM64_AUX_MEM(ARM64_X16, ARM64_MOD_NONE, 0, 0), 0ULL);
            if (!(ARM64_SIM_L_READ_REG(ARM64_X18) & 255ULL)) {
                __u64 __a64_copy_count = ARM64_SIM_L_READ_REG(ARM64_X16) + 1ULL;
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X16, __a64_copy_count, ARM64_WIDTH_64);
                ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X17, __a64_copy_count, ARM64_WIDTH_64);
                ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_TST_IMM, ARM64_X18, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_ALU(0, ARM64_MOD_NONE, 0), 255ULL);
                goto arm64_l_3864;
            }
#if !defined(__bpf__) && !defined(__BPF__)
            ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X16, ARM64_SIM_L_READ_REG(ARM64_X16) + 1ULL, ARM64_WIDTH_64);
#endif
        }
        ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X16, __a64_copy_bound, ARM64_WIDTH_64);
        if (__a64_copy_bound) {
            ARM64_SIM_L_WRITE_REG_WIDTH(ARM64_X17, __a64_copy_bound, ARM64_WIDTH_64);
        }
        ARM64_SIM_L_SET_SUB_FLAGS(__a64_copy_bound, __a64_copy_bound, ARM64_WIDTH_64);
        goto arm64_l_39bc;
    }

arm64_l_39bc: return 1;
arm64_l_3864: return 0;
}
int main(void) {
 static __u8 src[4095],dst[4095],expected[4095]; unsigned cases=0;
 for (fast=0;fast<=1;fast++) for(unsigned bound=0;bound<=4094;bound++)
 for(unsigned scenario=0;scenario<7;scenario++) {
  memset(src,scenario%2?255:127,sizeof(src)); memset(dst,0xa5,sizeof(dst));memset(expected,0xa5,sizeof(expected));
  int zero=scenario==0?0:scenario==1?(int)bound/2:scenario==2?(int)bound-1:scenario==3?(int)bound:-1;
  if(zero>=0) src[zero]=0;
  fail_at=scenario==4?0:scenario==5?(int)bound/2:-1;
  for(unsigned j=0;j<32;j++) r[j]=0xabc0000000000000ULL+j;
  r[8]=(uintptr_t)dst;r[14]=(uintptr_t)src;r[15]=bound;r[16]=0;
  __u64 original17=r[17],original18=r[18],original25=r[25];
  unsigned count=0;__u64 last=original18,next=original17;int exit_kind,expected_flags;
  for(;;) {
   if(count==bound){exit_kind=1;expected_flags=6;break;}
   next=count+1;last=count==(unsigned)fail_at?0:src[count];expected[count]=last;count++;
   if(!last){exit_kind=0;expected_flags=4;break;}
  }
  int got=lowered();
  if(got!=exit_kind||r[16]!=count||r[17]!=next||r[18]!=last||r[25]!=original25||flag!=expected_flags||memcmp(dst,expected,sizeof(dst))) {
   printf("FAIL fast=%d bound=%u scenario=%u exit=%d/%d flags=%d/%d\n",fast,bound,scenario,got,exit_kind,flag,expected_flags);return 1;
  }
  cases++;
 }
 printf("PASS %u differential byte/exit/flag/register cases; bounds 0..4094; generic and invariant-coordinate paths\n",cases);return 0;
}
