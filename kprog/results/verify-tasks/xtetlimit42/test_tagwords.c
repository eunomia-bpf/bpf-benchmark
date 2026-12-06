#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint8_t __u8;
typedef uint16_t __u16;
typedef uint32_t __u32;
typedef uint64_t __u64;
typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_VALUE_WORDS(OP)
#include "/var/tmp/kprog-worktrees/kprog-xtetlimit42/kprog/verifier_range_shaping.h"
int main(void) {
    uint64_t state=0x123456789abcdefULL;
    unsigned cases=0;
    for (unsigned trial=0; trial<4096; ++trial) {
        state=state*6364136223846793005ULL+1;
        for (unsigned i=0; i<8; ++i) for (unsigned tag=0; tag<32; ++tag) {
            uint32_t word=(uint32_t)state;
            uint64_t old=word;
            X86_SIM_L_NIBBLE_SET(word,i,tag);
            uint64_t expected=(old & ~(15ULL<<(4*i))) | ((uint64_t)(tag&15)<<(4*i));
            if (word!=expected) abort();
            for (unsigned j=0; j<8; ++j) {
                unsigned want=j==i ? tag&15 : (old>>(4*j))&15;
                if (X86_SIM_L_NIBBLE_GET(word,j)!=want) abort();
            }
            ++cases;
        }
    }
    printf("tagword representation: %u updates, %u reads passed\n",cases,cases*8);
}
