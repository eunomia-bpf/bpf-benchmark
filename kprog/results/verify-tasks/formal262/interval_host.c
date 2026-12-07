/* Finite native guard/partial-register evidence for post-l8qdMM. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static unsigned native_path(uint8_t byte, uint32_t base, uint32_t *result) {
    uint32_t value = UINT32_MAX, taken;
    __asm__ volatile(
        "movzbl %[byte], %%ecx\n\t"
        "movl %%ecx, %%edx\n\t"
        "andb $0xf0, %%dl\n\t"
        "cmpb $0x40, %%dl\n\t"
        "jne 1f\n\t"
        "movl %%ecx, %%edx\n\t"
        "andb $0xe, %%dl\n\t"
        "cmpb $6, %%dl\n\t"
        "jb 1f\n\t"
        "shlb $2, %%cl\n\t"
        "movzbl %%cl, %%ecx\n\t"
        "addl %[base], %%ecx\n\t"
        "addl $-20, %%ecx\n\t"
        "movl %%ecx, %[value]\n\t"
        "movl $1, %[taken]\n\t"
        "jmp 2f\n\t"
        "1: movl $0, %[taken]\n\t"
        "2:"
        : [value] "+&r"(value), [taken] "=&r"(taken)
        : [byte] "m"(byte), [base] "r"(base)
        : "rcx", "rdx", "cc");
    *result = value;
    return taken;
}

static void require(int condition, const char *what) {
    if (!condition) { fprintf(stderr, "%s\n", what); exit(1); }
}

int main(void) {
    unsigned accepted = 0, rejected = 0, copied = 0, tail_stores = 0;
    unsigned max_end[2] = {0, 0};
    for (unsigned b = 0; b < 256; ++b) {
        unsigned guarded = (b & 0xf0U) == 0x40U && (b & 0xeU) >= 6U;
        unsigned shifted = (b << 2) & 255U;
        unsigned reconstructed = ((b << 2) & 195U) | ((b & 15U) << 2);
        require(reconstructed == shifted, "partial-byte reconstruction changed value");
        require(((b & 0xeU) >= 6U) == ((b & 15U) >= 6U), "low guard equivalence");
        for (unsigned k = 0; k < 2; ++k) {
            uint32_t base = 20U + 20U * k, got;
            unsigned taken = native_path((uint8_t)b, base, &got);
            require(taken == guarded, "native branch differs from byte predicate");
            if (!taken) {
                require(got == UINT32_MAX, "rejected branch changed output");
                ++rejected;
                continue;
            }
            ++accepted;
            require(b >= 0x46U && b <= 0x4fU, "guarded producer byte interval");
            require((b & 48U) == 0U, "high guard did not eliminate raw middle bits");
            require(shifted >= 24U && shifted <= 60U && !(shifted & 3U), "shift interval");
            uint32_t length = shifted + base - 20U;
            require(got == length, "native length differs from guarded reconstruction");
            /* P0x7a4..P0x7c7: native qword loop and optional four-byte tail. */
            unsigned offset = 0, end = 56;
            require(length >= 8U, "short-copy branch reached loop model");
            for (;;) {
                unsigned begin = 56U + offset;
                end = begin + 8U;
                require(end <= 192U || begin >= 200U, "qword overlaps cell 24");
                ++copied;
                unsigned next = offset + 8U;
                unsigned continue_loop = offset + 16U <= length;
                offset = next;
                if (!continue_loop) break;
            }
            if (length & 4U) {
                unsigned begin = 56U + offset;
                end = begin + 4U;
                require(end <= 192U || begin >= 200U, "tail overlaps cell 24");
                ++tail_stores;
            }
            require(end == 56U + length, "native copy extent differs from length");
            if (end > max_end[k]) max_end[k] = end;
        }
    }
    require(accepted == 20U && rejected == 492U, "finite guard cardinality");
    printf("{\"status\":\"PASS\",\"native_cases\":512,\"accepted_paths\":%u,"
           "\"rejected_paths\":%u,\"reconstruction_cases\":256,"
           "\"qword_stores\":%u,\"tail_stores\":%u,"
           "\"shift_values\":[24,28,32,36,40,44,48,52,56,60],"
           "\"copy_end_base20\":%u,\"copy_end_base40\":%u}\n",
           accepted, rejected, copied, tail_stores, max_end[0], max_end[1]);
    return 0;
}
