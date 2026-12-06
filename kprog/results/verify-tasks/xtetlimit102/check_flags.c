#include <stdint.h>
#include <stdio.h>
typedef int32_t __s32; typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define X86_WIDTH_64 8
#define X86_WIDTH_32 4
#define X86_SIM_L_EFFECTIVE_WIDTH(x) (x)
static uint64_t x86_width_mask(unsigned w){return w==8?UINT64_MAX:((1ULL<<(8*w))-1);}
static uint64_t x86_width_sign_mask(unsigned w){return 1ULL<<(8*w-1);}
#include "/var/tmp/kprog-worktrees/kprog-xtetlimit102/kprog/formal/generated/x86_sub_flags.h"
#include "/var/tmp/kprog-worktrees/kprog-xtetlimit102/kprog/formal/generated/x86_aux_flags.h"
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
static int compare(uint64_t __lhs,uint64_t __rhs){
 unsigned __x86_cf,__x86_zf,__x86_sf,__x86_of,__x86_pf,__x86_af;
 X86_SIM_L_SET_SUB_FLAGS(__lhs,__rhs,__lhs-__rhs,X86_WIDTH_64);
 __x86_of=__x86_sf ^ ((__s64)__lhs < (__s64)__rhs);
 uint64_t result=__lhs,flags;
 __asm__ volatile("subq %2,%0; pushfq; popq %1" : "+r"(result), "=r"(flags):"r"(__rhs):"cc");
 unsigned actual=(__x86_cf<<0)|(__x86_pf<<2)|(__x86_af<<4)|(__x86_zf<<6)|(__x86_sf<<7)|(__x86_of<<11);
 if(actual!=(flags&0x8d5U)){fprintf(stderr,"flag difference\n");return 1;}return 0;
}
static int compare32(uint64_t __lhs,uint64_t __rhs){
 __lhs=(uint32_t)__lhs; __rhs=(uint32_t)__rhs;
 unsigned __x86_cf,__x86_zf,__x86_sf,__x86_of,__x86_pf,__x86_af;
 X86_SIM_L_SET_SUB_FLAGS(__lhs,__rhs,__lhs-__rhs,X86_WIDTH_32);
 __x86_of=__x86_sf ^ ((__s32)__lhs < (__s32)__rhs);
 uint32_t result=__lhs; uint64_t flags;
 __asm__ volatile("subl %k2,%0; pushfq; popq %1" : "+r"(result), "=r"(flags):"r"((uint32_t)__rhs):"cc");
 unsigned actual=(__x86_cf<<0)|(__x86_pf<<2)|(__x86_af<<4)|(__x86_zf<<6)|(__x86_sf<<7)|(__x86_of<<11);
 if(actual!=(flags&0x8d5U)){fprintf(stderr,"flag difference\n");return 1;}return 0;
}
int main(void){
 uint64_t edges[]={0,1,2,0xff,0x100,0x7fffffffULL,0x80000000ULL,0xffffffffULL,0x100000000ULL,0x7fffffffffffffffULL,0x8000000000000000ULL,UINT64_MAX};
 unsigned count=0;
 for(unsigned i=0;i<12;i++)for(unsigned j=0;j<12;j++){if(compare(edges[i],edges[j])||compare32(edges[i],edges[j]))return 1;count+=2;}
 uint64_t state=0xf55ba341c1da59ULL;
 for(unsigned i=0;i<200000;i++){state^=state<<13;state^=state>>7;state^=state<<17;uint64_t a=state;state^=state<<13;state^=state>>7;state^=state<<17;if(compare(a,state)||compare32(a,state))return 1;count+=2;}
 printf("{\"native_flag_comparisons\":%u,\"mismatches\":0}\n",count);return 0;
}
