#include <assert.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <linux/types.h>
#include "kprog/arm64/arm64_sim.h"
#include "kprog/formal/generated/arm64_alu_handler.h"
#include "kprog/formal/generated/ptr_add.h"

/* ALU tag routing for ordinary GPR destinations, using the canonical gates.
 * The scalar write drops the tag; the pointer write attaches its input tag.
 * SP and ORR special cases cannot apply to X9/X10 ADD/SUB immediate. */
static unsigned alu_tag(unsigned op, unsigned width, unsigned tag)
{
    if (KPROG_ARM64_ALU_USE_STACK_SUB(width, op, 0, tag == 4))
        return 4;
    if (KPROG_ARM64_ALU_USE_POINTER(width, op, 0, tag == 0))
        return KPROG_PTR_ADD64_TAG(tag);
    return 0;
}

int main(void)
{
    const uint64_t values[] = {0, 1, 15, 16, 17, UINT32_MAX,
        UINT64_C(1) << 32, (UINT64_C(1) << 63) - 1,
        UINT64_C(1) << 63, UINT64_MAX - 16, UINT64_MAX};
    unsigned assertions = 0;
    unsigned reverse_assertions = 0;
    puts("origin_tag,sub_x9_tag,reconstructed_x10_tag,tag_preserved");
    for (unsigned tag = 0; tag <= 10; ++tag) {
        unsigned tag9 = alu_tag(ARM64_ALU_SUB, ARM64_WIDTH_64, tag);
        unsigned restored = alu_tag(ARM64_ALU_ADD, ARM64_WIDTH_64, tag9);
        printf("%u,%u,%u,%u\n", tag, tag9, restored, restored == tag);
        assert((restored == tag) == (tag == 0 || tag == 4));
        assert(alu_tag(ARM64_ALU_ADD, ARM64_WIDTH_64, tag) == tag);
        assert(alu_tag(ARM64_ALU_ADD, ARM64_WIDTH_32, tag) == 0);
        /* Either establishing form makes a non-scalar X9 share X10's tag.
         * Keeping X10's typed payload and X9's tag therefore retains the
         * required source provenance for a future X9 reconstruction. */
        assert(tag9 == 0 || tag9 == tag);
        assert(tag == 0 || tag == alu_tag(ARM64_ALU_ADD, ARM64_WIDTH_64, tag));
        for (unsigned n = 0; n < sizeof(values)/sizeof(*values); ++n) {
            uint64_t x10 = values[n], x9 = x10 - UINT64_C(16);
            assert(x9 + UINT64_C(16) == x10);
            ++assertions;
            for (unsigned form = 0; form < 2; ++form) {
                unsigned original_tag9 = form ? tag9 : tag;
                unsigned original_tag10 = form ? tag : alu_tag(ARM64_ALU_ADD, ARM64_WIDTH_64, tag);
                assert(original_tag9 == 0 || original_tag9 == original_tag10);
                uint64_t reconstructed9 = x10 - UINT64_C(16);
                assert(reconstructed9 == x9);
                if (original_tag9)
                    assert(KPROG_PTR_ADD64_TAG(original_tag10) == original_tag9);
                ++reverse_assertions;
            }
        }
    }
    assert((uint64_t)(uint32_t)(UINT64_C(1) << 32) != (UINT64_C(1) << 32));
    fprintf(stderr, "tag cases=11; payload cases=%u; full-width modulo identities pass\n", assertions);
    fprintf(stderr, "reverse payload/tag cases=%u; keeping X10 plus X9 tag preserves the modeled pair\n", reverse_assertions);
}
