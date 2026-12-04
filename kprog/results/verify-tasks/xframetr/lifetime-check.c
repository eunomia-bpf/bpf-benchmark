#include <stdint.h>
#include <assert.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_BYTES 64U
#define KPROG_X86_STACK_WORDS(N) (((N)+7)/8)
#define X86_SIM_STACK_VALUE_WORDS(M) M(0) M(1)
#define X86_SIM_TAG_SCALAR 0U
#define X86_SIM_TAG_STACK 2U
#define X86_WIDTH_8 1
#define X86_WIDTH_16 2
#define X86_WIDTH_32 4
#define X86_WIDTH_64 8
#define X86_SIM_L_EFFECTIVE_WIDTH(N) (N)
#define X86_SIM_L_STACK_SP() (-64LL)
#include "/var/tmp/kprog-worktrees/kprog-xframetr/kprog/verifier_range_shaping.h"
#ifdef CANDIDATE
#undef X86_SIM_L_SV_DECLARE
#define X86_SIM_L_SV_DECLARE(I) void *volatile X86_SIM_L_SV_PTR(I);
#undef X86_SIM_L_SV_CLEAR_ONE
#define X86_SIM_L_SV_CLEAR_ONE(I) do { X86_SIM_L_SV_TAG_SET(I, X86_SIM_TAG_SCALAR); } while(0);
#endif
int main(void) {
    X86_SIM_L_DECLARE_STACK_VALUES();
    struct x86_sim_stack_value value;
    struct { void *ptr; } __x86_rsp = { (void *)(long)-56 };
    /* An initially scalar cell has no saved value, including after erase. */
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 0, 8);
    assert(value.tag == 0 && value.pointer == 0);
    X86_SIM_L_STACK_VALUES_ERASE_BYTES(0, 8);
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 0, 8);
    assert(value.tag == 0 && value.pointer == 0);
    /* A write supplies its representative; an overlapping partial write
       removes it while preserving an independent neighboring cell. */
    X86_SIM_L_STACK_VALUES_SAVE(0, 8, (void *)(long)37, 0);
    X86_SIM_L_STACK_VALUES_SAVE(8, 8, (void *)(long)73, 0);
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 0, 8);
    assert(value.tag == X86_SIM_TAG_SPILLED_SCALAR && (long)value.pointer == 37);
    X86_SIM_L_STACK_VALUES_ERASE_BYTES(2, 1);
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 0, 8);
    assert(value.tag == 0 && value.pointer == 0);
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 8, 8);
    assert(value.tag == X86_SIM_TAG_SPILLED_SCALAR && (long)value.pointer == 73);
    /* Zero-length helper writes preserve values. Narrow cells answer only
       the original read width, and a new full write replaces the old cell. */
    X86_SIM_L_STACK_VALUES_ERASE_BYTES(8, 0);
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 8, 8);
    assert((long)value.pointer == 73);
    X86_SIM_L_STACK_VALUES_SAVE_IMM(0, 4, 0x12345678U);
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 0, 4);
    assert(value.tag == X86_SIM_TAG_SPILLED_U32 && (long)value.pointer == 0x12345678U);
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 0, 8);
    assert(value.tag == 0 && value.pointer == 0);
    X86_SIM_L_STACK_VALUES_SAVE(0, 8, (void *)(long)91, 0);
    X86_SIM_L_STACK_VALUES_CALL_FRAME();
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 0, 8);
    assert(value.tag == 0 && value.pointer == 0);
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 8, 8);
    assert((long)value.pointer == 73);
    X86_SIM_L_STACK_VALUES_CLEAR();
    X86_SIM_L_STACK_VALUES_READ_INTO(value, 8, 8);
    assert(value.tag == 0 && value.pointer == 0);
    return 0;
}
