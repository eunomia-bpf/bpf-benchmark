#define __bpf__ 1
#define ARM64_SIM_ENABLE_STACK 1
#define ARM64_SIM_STACK_BYTES 64U
#define ARM64_SIM_STACK_BIAS 64LL
#define ARM64_SIM_STACK_POINTER_WORDS(M) M(0) M(1) M(2) M(3) M(4) M(5) M(6) M(7)
#include "/workspaces/repository/kprog/arm64/arm64_sim_local_bpf.h"
/* Execute the leaf memory store on the host while retaining B-only cells. */
#undef KPROG_ARM64_STORE_ACCESS
#define KPROG_ARM64_STORE_ACCESS(BITS, ADDR, VALUE)     (*(volatile __u##BITS *)(ADDR) = (__u##BITS)(VALUE))
#include <assert.h>
#include <stdio.h>
int main(void) {
    ARM64_SIM_L_DECLARE_STACK();
    __u64 __a64_numeric_sp=0, __a64_numeric_return=0;
    __u8 __a64_numeric_sp_valid=1, __a64_numeric_return_valid=1;
    __a64_sp = -64;
    __u64 value;
    __u8 tag;
    ARM64_SIM_L_STACK_WRITE_OWNED(-64, ARM64_WIDTH_64, 2047, ARM64_SIM_TAG_SCALAR);
    ARM64_SIM_L_STACK_READ_OWNED_INTO(value, -64, ARM64_WIDTH_64);
    assert(value == 2047);
    ARM64_SIM_L_STACK_READ_TAG_INTO(tag, -64, ARM64_WIDTH_64);
    assert(tag == ARM64_SIM_TAG_SCALAR);
    ARM64_SIM_L_STACK_WRITE_OWNED(-64, ARM64_WIDTH_8, 0, ARM64_SIM_TAG_SCALAR);
    ARM64_SIM_L_STACK_READ_OWNED_INTO(value, -64, ARM64_WIDTH_64);
    assert(value == 1792);
    ARM64_SIM_L_STACK_WRITE_OWNED(-56, ARM64_WIDTH_64, 2047, ARM64_SIM_TAG_SCALAR);
    __a64_stack.q[2] = __a64_stack.q[1];
    ARM64_SIM_L_MEMORY_TAG_TRANSFER(-48, ARM64_SIM_TAG_STACK, -56, ARM64_SIM_TAG_STACK, 8, 1);
    ARM64_SIM_L_STACK_READ_OWNED_INTO(value, -48, ARM64_WIDTH_64);
    assert(value == 2047);
    __a64_stack.q[2] = 123;
    ARM64_SIM_L_MEMORY_TAG_TRANSFER(-48, ARM64_SIM_TAG_STACK, 0, ARM64_SIM_TAG_SCALAR, 8, 0);
    ARM64_SIM_L_STACK_READ_OWNED_INTO(value, -48, ARM64_WIDTH_64);
    assert(value == 123);
    __a64_stack.q[1] = 456;
    ARM64_SIM_L_SCALAR_STACK_INVALIDATE();
    ARM64_SIM_L_STACK_READ_OWNED_INTO(value, -56, ARM64_WIDTH_64);
    assert(value == 456);
    ARM64_SIM_L_STACK_WRITE_OWNED(-56, ARM64_WIDTH_64, 2047, ARM64_SIM_TAG_SCALAR);
    ARM64_SIM_L_STORE_ADDR((void *)&__a64_stack.q[1], ARM64_WIDTH_64, 789);
    ARM64_SIM_L_STACK_READ_OWNED_INTO(value, -56, ARM64_WIDTH_64);
    assert(value == 789);
    ARM64_SIM_L_STACK_WRITE_OWNED(-56, ARM64_WIDTH_64, 2047, ARM64_SIM_TAG_SCALAR);
    __a64_stack.q[1] = 987;
    ARM64_SIM_L_MEMORY_TAG_TRANSFER(0, ARM64_SIM_TAG_MAP_VALUE, 0, ARM64_SIM_TAG_SCALAR, 8, 0);
    ARM64_SIM_L_STACK_READ_OWNED_INTO(value, -56, ARM64_WIDTH_64);
    assert(value == 987);
    puts("scalar local cells: store, partial write, private copy, helper output, unknown extent, alias stores and alias helper output passed");
    return 0;
}
