/* Catch lost typed-pointer reloads and stale facts after partial writes. */
#include <stdio.h>
#include <stdint.h>
#define ARM64_SIM_ENABLE_STACK 1
#define ARM64_SIM_STACK_BYTES 1024U
#define ARM64_SIM_STACK_BIAS 1024LL
#include "../../arm64/arm64_sim_local_bpf.h"
/* The oracle supplies one explicit entry/environment outcome per visit. */
#undef ARM64_SIM_L_UNSPECIFIED
#define ARM64_SIM_L_UNSPECIFIED() 0ULL
#undef NATIVE_LAB_ENTRY_INPUT
#define NATIVE_LAB_ENTRY_INPUT(KIND) 0UL
#undef ARM64_SIM_L_UNSUPPORTED_OPCODE
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() __builtin_trap()

int main(void)
{
    ARM64_SIM_L_DECLARE_STATE();
    ARM64_SIM_L_DECLARE_STACK();
    __a64_sp = -1024;
    unsigned checks = 0;
    for (unsigned tag = ARM64_SIM_TAG_ABI; tag <= ARM64_SIM_TAG_MAP_VALUE; tag++) {
        if (tag == ARM64_SIM_TAG_STACK || tag == ARM64_SIM_TAG_RETURN)
            continue;
        const uint64_t pointer = (uint64_t)(uintptr_t)&checks;
        ARM64_SIM_L_STACK_WRITE_TAG(-16, ARM64_WIDTH_64, pointer, tag);
        uint64_t observed;
        ARM64_SIM_L_STACK_READ_OWNED_INTO(observed, -16, ARM64_WIDTH_64);
        if (observed != pointer) return 1;
        uint8_t observed_tag;
        ARM64_SIM_L_STACK_READ_TAG_INTO(observed_tag, -16, ARM64_WIDTH_64);
        if (observed_tag != tag) return 2;
        checks += 2;
        ARM64_SIM_L_STACK_WRITE_TAG(-15, ARM64_WIDTH_8, 0x5a, ARM64_SIM_TAG_SCALAR);
        ARM64_SIM_L_STACK_READ_TAG_INTO(observed_tag, -16, ARM64_WIDTH_64);
        if (observed_tag != ARM64_SIM_TAG_SCALAR) return 3;
        checks++;
        ARM64_SIM_L_STACK_WRITE_TAG(-16, ARM64_WIDTH_64, pointer, tag);
        ARM64_SIM_L_MEMORY_TAG_TRANSFER(-8, ARM64_SIM_TAG_STACK, -16,
                                        ARM64_SIM_TAG_STACK, 8, 1);
#if defined(__bpf__) || defined(__BPF__)
        ARM64_SIM_L_STACK_POINTER_READ_INTO(observed, 127);
        if (observed != pointer) return 4;
        checks++;
#endif
        __a64_sp = 0;
        ARM64_SIM_L_STACK_RELEASE(-1024);
        ARM64_SIM_L_STACK_READ_TAG_INTO(observed_tag, -16, ARM64_WIDTH_64);
        if (observed_tag != ARM64_SIM_TAG_SCALAR) return 5;
        checks++;
        __a64_sp = -1024;
    }
    ARM64_SIM_L_STACK_WRITE(-1024, ARM64_WIDTH_8, 2);
    uint64_t first;
    ARM64_SIM_L_STACK_READ_OWNED_INTO(first, -1024, ARM64_WIDTH_8);
    if (first != 2) return 6;
    printf("{\"checks\":%u,\"first_byte\":%llu}\n", checks, (unsigned long long)first);
    return 0;
}
