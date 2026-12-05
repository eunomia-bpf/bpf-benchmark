#include <stdint.h>
#include <stdio.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_BYTES 16U
#define KPROG_X86_STACK_WORDS(N) (((N)+7U)/8U)
#ifndef TEST_ARRAY_LAYOUT
#define X86_SIM_STACK_VALUE_WORDS(OP) OP(0) OP(1)
#endif
#define X86_SIM_TAG_SCALAR 0U
#define X86_WIDTH_8 1U
#define X86_WIDTH_16 2U
#define X86_WIDTH_32 4U
#define X86_WIDTH_64 8U
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() sp
#include "kprog/verifier_range_shaping.h"

int main(void)
{
    unsigned cases=0;
    const unsigned widths[]={0,1,2,4,8,16};
    const unsigned indices[]={0,4,8,16};
    const int sps[]={-16,-8,0};
    for (unsigned tag=0;tag<16;tag++)
        for (unsigned w=0;w<6;w++)
            for (unsigned i=0;i<4;i++)
                for (unsigned s=0;s<3;s++) {
                    unsigned width=widths[w],index=indices[i];
                    int sp=sps[s];
                    X86_SIM_L_DECLARE_STACK_VALUES();
                    X86_SIM_L_SV_PTR(0)=(void *)(uintptr_t)0x1234;
                    X86_SIM_L_SV_PTR(1)=(void *)(uintptr_t)0x5678;
                    X86_SIM_L_SV_TAG_SET(0,tag);
                    X86_SIM_L_SV_TAG_SET(1,tag);
                    struct x86_sim_stack_value result;
                    X86_SIM_L_STACK_VALUES_READ_INTO(result,index,width);
                    unsigned narrow=X86_SIM_L_SPILLED_NARROW_TAG(width);
                    int matches=index<16 && index%8==0 && (int)index-16>=sp &&
                        (width==8 || narrow!=0) && tag!=0 &&
                        (narrow==0 ? tag<10 : tag==narrow);
                    void *expected=matches ? (void *)(uintptr_t)(index==0?0x1234:0x5678) : 0;
                    if(result.tag!=(matches?tag:0) || result.pointer!=expected) {
                        fprintf(stderr,"mismatch tag=%u width=%u index=%u sp=%d\n",tag,width,index,sp);
                        return 1;
                    }
                    cases++;
                }
    printf("saved-cell value/type/lifetime cases: %u passed\n",cases);
    return 0;
}
