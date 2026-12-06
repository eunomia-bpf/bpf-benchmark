#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define X86_WIDTH_64 8U
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
static __u64 x86_width_mask(__u8 w) { return w==8 ? UINT64_MAX : (1ULL<<(w*8))-1; }
static __u64 x86_width_sign_mask(__u8 w) { return 1ULL<<(w*8-1); }
#define KPROG_C_VALUE_BARRIER_VAR(V) asm volatile("" : "+r"(V))
static __u64 input_word; static int reads;
#define X86_SIM_L_STACK_READ(OFF,W) (reads++, (OFF)==-264 && (W)==8 ? input_word : (abort(),0ULL))
#include "/var/tmp/kprog-worktrees/kprog-copyhelper140/kprog/formal/generated/x86_sub_flags.h"
#include "/var/tmp/kprog-worktrees/kprog-copyhelper140/kprog/formal/generated/x86_aux_flags.h"
#include "/var/tmp/kprog-worktrees/kprog-copyhelper140/kprog/formal/generated/x86_sbb_result.h"
#include "/var/tmp/kprog-worktrees/kprog-copyhelper140/kprog/formal/generated/x86_immediate.h"
static __u64 x86_store_imm_value(__u64 v,__u8 w){return KPROG_X86_IMMEDIATE_VALUE(v,w);}
#define X86_SIM_L_SET_SUB_FLAGS(LHS, RHS, RESULT, WIDTH)                    \
	do {                                                               \
		__u8 __x86_sub_width = X86_SIM_L_EFFECTIVE_WIDTH(WIDTH);  \
		__u64 __x86_sub_mask = x86_width_mask(__x86_sub_width);   \
		__u64 __x86_sub_a = (LHS) & __x86_sub_mask;               \
		__u64 __x86_sub_b = (RHS) & __x86_sub_mask;               \
		__u64 __x86_sub_r = (RESULT) & __x86_sub_mask;            \
		__u64 __x86_sub_sign = x86_width_sign_mask(__x86_sub_width);\
		KPROG_X86_SET_SUB_FLAGS(__x86_cf, __x86_zf, __x86_sf,   \
			__x86_of, __x86_sub_a, __x86_sub_b, __x86_sub_r, \
			__x86_sub_sign);                                    \
		__x86_pf = KPROG_X86_PARITY(__x86_sub_r);              \
		__x86_af = KPROG_X86_AUX_CARRY(__x86_sub_a,            \
			__x86_sub_b, __x86_sub_r);                      \
	} while (0)
static __u64 specialized(__u64 input) {
 __u64 __x86_cf=0,__x86_zf=0,__x86_sf=0,__x86_of=0,__x86_pf=0,__x86_af=0;
 input_word=input; reads=0;
	do {
		__u64 lhs = X86_SIM_L_STACK_READ(-264, X86_WIDTH_64);
		__u64 rhs = x86_store_imm_value(137438957566ULL, X86_WIDTH_64);
		if (rhs && !(rhs & (rhs - 1))) KPROG_C_VALUE_BARRIER_VAR(rhs);
		X86_SIM_L_SET_SUB_FLAGS(lhs, rhs, KPROG_X86_SBB_RESULT(lhs, rhs, 0), X86_WIDTH_64);
		__x86_of = __x86_sf ^ ((__s64)lhs < (__s64)rhs);
	} while (0);

 if(reads!=1) abort();
 return __x86_cf | (__x86_pf<<2) | (__x86_af<<4) | (__x86_zf<<6) | (__x86_sf<<7) | (__x86_of<<11);
}
static __u64 native_flags(__u64 x) { __u64 flags;
 asm volatile("cmpq $4094,%1; pushfq; popq %0" : "=r"(flags) : "r"(x) : "cc");
 return flags & 0x8d5;
}
int main(void){
 __u64 fixed[]={0,1,4093,4094,4095,0x7fffffffffffffffULL,0x8000000000000000ULL,0xffffffffffffffffULL};
 unsigned n=0;
 for(unsigned i=0;i<sizeof(fixed)/sizeof(fixed[0]);i++,n++) if(specialized(fixed[i])!=native_flags(fixed[i])) return 1;
 __u64 seed=140;
 for(unsigned i=0;i<100000;i++,n++){seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;if(specialized(seed)!=native_flags(seed))return 2;}
 printf("{\"native_cmp_cases\":%u,\"flags_checked\":6,\"reads_per_case\":1}\n",n);
}
