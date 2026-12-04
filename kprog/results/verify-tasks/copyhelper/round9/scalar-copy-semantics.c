#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64;
typedef uint32_t __u32;
typedef uint8_t __u8;
#define ARM64_SIM_LOCAL_BPF_H 1
#define __bpf__ 1
#define ARM64_SIM_L_UNSPECIFIED() 0
#define bpf_for(i, a, b) for ((i) = (a); (i) < (int)(b); ++(i))
static uintptr_t fault_start, fault_end;
static long bpf_probe_read_kernel(void *dst, __u32 size, const void *source)
{
    uintptr_t first = (uintptr_t)source, last = first + size;
    if (size && first < fault_end && last > fault_start) {
        memset(dst, 0, size);
        return -14;
    }
    memmove(dst, source, size);
    return 0;
}
#include "VerifierLoopShaping.h"
static int check(const char *name, const unsigned char source[5], int fault,
                 const unsigned char expected[5], unsigned count, unsigned last,
                 int bulk_equal)
{
    struct arm64_sim_bpf_byte_span native, bulk;
    memset(&native, 'Z', sizeof(native));
    memset(&bulk, 'Z', sizeof(bulk));
    fault_start = fault < 0 ? 0 : (uintptr_t)source + fault;
    fault_end = fault < 0 ? 0 : (uintptr_t)source + 5;
    __u64 result = arm64_sim_bpf_copy_scalar8(&native, (uintptr_t)source, 5);
    bpf_probe_read_kernel(bulk.byte, 5, source);
    int equal = memcmp(native.byte, bulk.byte, 5) == 0;
    int pass = !memcmp(native.byte, expected, 5) && result == ((count << 8) | last)
               && equal == bulk_equal && native.byte[5] == 'Z';
    printf("%s\t%s\tnative_count=%llu\tnative_last=%u\tbulk_equal=%d\n",
           name, pass ? "pass" : "FAIL", (unsigned long long)(result >> 8),
           (unsigned)(result & 255), equal);
    return !pass;
}
int main(void)
{
    const unsigned char full[5] = {'A','B','C','D','E'};
    const unsigned char zero[5] = {'A','B',0,'D','E'};
    const unsigned char prefix[5] = {'A','B',0,'Z','Z'};
    const unsigned char start[5] = {0,'Z','Z','Z','Z'};
    int failed = check("nonzero-bound", full, -1, full, 5, 'E', 1);
    failed += check("first-zero-suffix", zero, -1, prefix, 3, 0, 0);
    failed += check("readable-prefix-page-fault", full, 2, prefix, 3, 0, 0);
    failed += check("page-bounded-first-byte-fault", full, 0, start, 1, 0, 0);
    return failed != 0;
}
