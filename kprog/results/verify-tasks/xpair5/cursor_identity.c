#include <stdint.h>
#include <stdio.h>
int main(void) {
    uint64_t cases = 0;
    const uint64_t high[] = {0, 1ULL << 32, 0x7fffffff00000000ULL,
                             0x8000000000000000ULL, 0xffffffff00000000ULL};
    for (unsigned h = 0; h < sizeof(high)/sizeof(high[0]); ++h)
        for (uint64_t low = 0; low <= 65536; ++low) {
            const uint64_t counts[] = {0,1,8,392,4096,UINT32_MAX,
                (uint32_t)(0U-(uint32_t)low),
                (uint32_t)(32000U-(uint32_t)low),UINT64_MAX};
            for (unsigned n = 0; n < sizeof(counts)/sizeof(counts[0]); ++n) {
                uint64_t cursor = high[h] | low, count = counts[n];
                uint32_t native_sum;
                __asm__ volatile ("leal (%1,%2), %0" : "=r"(native_sum)
                                  : "r"(cursor), "r"(count));
                uint32_t restored_low = native_sum - (uint32_t)count;
                uint64_t restored = (cursor & ~0xffffffffULL) | restored_low;
                if (restored != cursor) return 1;
                ++cases;
            }
        }
    printf("native LEA identity cases: %llu\n", (unsigned long long)cases);
    return 0;
}
