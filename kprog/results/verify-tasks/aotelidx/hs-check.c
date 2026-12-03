#include "../../../arm64/arm64_sim_local_bpf.h"
#include <assert.h>
#include <stdio.h>
#undef ARM64_SIM_L_READ_REG
#define ARM64_SIM_L_READ_REG(REG) ((REG) == 0 ? lhs : rhs)
#undef ARM64_SIM_L_READ_REG_INTO
#define ARM64_SIM_L_READ_REG_INTO(OUTPUT, REG) ((OUTPUT) = ARM64_SIM_L_READ_REG(REG))
#undef ARM64_SIM_L_UNSUPPORTED_OPCODE
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() __builtin_trap()
static void check(__u64 lhs, __u64 rhs, __u8 width, int immediate) {
    __u8 __a64_n=0, __a64_z=0, __a64_c=0, __a64_v=0;
    int taken=0;
    ARM64_SIM_A64_CMP_BRANCH(immediate ? ARM64_OP_CMP_IMM : ARM64_OP_CMP_REG,
        0, 1, width, 0, rhs, ARM64_COND_CS, yes);
    goto done;
yes: taken=1;
done:
    assert(taken == (width == ARM64_WIDTH_32 ? (__u32)lhs >= (__u32)rhs : lhs >= rhs));
    assert(taken == !!ARM64_SIM_L_EVAL_COND(ARM64_COND_CS));
    __u64 a=width == ARM64_WIDTH_32 ? (__u32)lhs : lhs;
    __u64 b=width == ARM64_WIDTH_32 ? (__u32)rhs : rhs;
    __u64 r=width == ARM64_WIDTH_32 ? (__u32)(a-b) : a-b;
    int shift=width == ARM64_WIDTH_32 ? 31 : 63;
    assert(__a64_z == (r==0)); assert(__a64_n == (r>>shift));
    assert(__a64_c == (a>=b));
    assert(__a64_v == (((a^b)&(a^r))>>shift));
}
int main(void) {
    const __u64 values[]={0,1,8,9,10,11,0x7fffffffULL,0x80000000ULL,0xffffffffULL,
        0x100000000ULL,0x7fffffffffffffffULL,0x8000000000000000ULL,~0ULL};
    unsigned n=0;
    for(unsigned i=0;i<sizeof(values)/sizeof(*values);i++)
      for(unsigned j=0;j<sizeof(values)/sizeof(*values);j++)
        for(int w=0;w<2;w++) for(int imm=0;imm<2;imm++) {
          check(values[i],values[j],w?ARM64_WIDTH_64:ARM64_WIDTH_32,imm);n++;
        }
    printf("HS boundary branch and NZCV observations: %u passed\n",n);
}
