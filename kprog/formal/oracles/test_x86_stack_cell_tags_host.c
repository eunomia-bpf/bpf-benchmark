/* x86 B stack cells (X86_SIM_STACK_VALUE_WORDS form): a pointer cell is one
 * volatile pointer slot plus one four-bit tag in a shared tag word. Checks the
 * facts the cells carry: a saved typed pointer reads back with its tag and
 * value, neighbouring cells in the same tag word and in the next tag word stay
 * independent, any scalar write overlapping the word drops the type (the
 * pointer slot is then unreachable), a clear drops every cell, and a word the
 * generator leaves out of X86_SIM_STACK_VALUE_WORDS (a store whose source can
 * only be a scalar gets no cell) neither saves a fact nor disturbs its
 * neighbours in the same tag word.
 *
 *   cc -O1 -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src -I../.. \
 *      oracles/test_x86_stack_cell_tags_host.c -o /tmp/cell-tags && /tmp/cell-tags
 */
#include <stdio.h>
#include <stdlib.h>
#define X86_SIM_ENABLE_STACK 1
#define X86_SIM_STACK_BYTES 256U
/* Words 1 and 3 share tag word 0, word 17 is in tag word 1. */
#define X86_SIM_STACK_VALUE_WORDS(M) M(1) M(3) M(17)
#include "kprog/x86/x86_sim_local_bpf.h"

unsigned long native_lab_entry_input(unsigned int kind)
{
    (void)kind;
    return 0;
}

static int failures;
#define CHECK(COND) do { if (!(COND)) { fprintf(stderr, "line %d: %s\n", __LINE__, #COND); ++failures; } } while (0)

#define READ(WORD) X86_SIM_L_STACK_VALUES_READ((__u64)(WORD) * 8U, X86_WIDTH_64)
#define SAVE(WORD, PTR, TAG) X86_SIM_L_STACK_VALUES_SAVE((__u64)(WORD) * 8U, X86_WIDTH_64, (PTR), (TAG))

int main(void)
{
    static char target[3];
    X86_SIM_ENTRY_RAW((void *)0);
    __x86_rsp.ptr = (void *)-256L;

    SAVE(1, &target[0], X86_SIM_TAG_MAP_VALUE);
    SAVE(3, &target[1], X86_SIM_TAG_CODE);
    SAVE(17, &target[2], X86_SIM_TAG_PACKET_END);
    struct x86_sim_stack_value a = READ(1), b = READ(3), c = READ(17);
    CHECK(a.tag == X86_SIM_TAG_MAP_VALUE && a.pointer == &target[0]);
    CHECK(b.tag == X86_SIM_TAG_CODE && b.pointer == &target[1]);
    CHECK(c.tag == X86_SIM_TAG_PACKET_END && c.pointer == &target[2]);

    /* A scalar store over word 3 drops that type only. */
    X86_SIM_L_STACK_VALUES_ERASE(3U * 8U, X86_WIDTH_64);
    a = READ(1); b = READ(3); c = READ(17);
    CHECK(a.tag == X86_SIM_TAG_MAP_VALUE && a.pointer == &target[0]);
    CHECK(b.tag == X86_SIM_TAG_SCALAR && b.pointer == 0);
    CHECK(c.tag == X86_SIM_TAG_PACKET_END && c.pointer == &target[2]);

    /* A one-byte store inside word 1 overlaps it. */
    X86_SIM_L_STACK_VALUES_ERASE(1U * 8U + 5U, X86_WIDTH_8);
    a = READ(1); c = READ(17);
    CHECK(a.tag == X86_SIM_TAG_SCALAR && a.pointer == 0);
    CHECK(c.tag == X86_SIM_TAG_PACKET_END);

    /* A byte count that ends just before word 17 leaves it. */
    X86_SIM_L_STACK_VALUES_ERASE_BYTES(17U * 8U - 8U, 8U);
    c = READ(17);
    CHECK(c.tag == X86_SIM_TAG_PACKET_END && c.pointer == &target[2]);
    X86_SIM_L_STACK_VALUES_ERASE_BYTES(17U * 8U - 8U, 9U);
    c = READ(17);
    CHECK(c.tag == X86_SIM_TAG_SCALAR);

    /* A scalar save retains its value; a narrow save leaves that full word. */
    SAVE(1, &target[0], X86_SIM_TAG_SCALAR);
    a = READ(1);
    CHECK(a.tag == X86_SIM_TAG_SPILLED_SCALAR && a.pointer == &target[0]);
    X86_SIM_L_STACK_VALUES_SAVE(1U * 8U, X86_WIDTH_32, &target[0], X86_SIM_TAG_MAP_VALUE);
    a = READ(1);
    CHECK(a.tag == X86_SIM_TAG_SPILLED_SCALAR && a.pointer == &target[0]);

    /* Every tag value up to the largest round-trips through its nibble. */
    for (unsigned tag = 1; tag <= X86_SIM_TAG_CODE; ++tag) {
        SAVE(3, &target[1], tag);
        b = READ(3);
        CHECK(b.tag == tag && b.pointer == &target[1]);
    }
    SAVE(1, &target[0], X86_SIM_TAG_ABI);
    X86_SIM_L_STACK_VALUES_CLEAR();
    a = READ(1); b = READ(3);
    CHECK(a.tag == X86_SIM_TAG_SCALAR && b.tag == X86_SIM_TAG_SCALAR);

    /* Words 0, 2 and 10 are dropped cells: a save there is not kept, their
     * reads stay scalar, and erasing them leaves the listed neighbours. */
    SAVE(1, &target[0], X86_SIM_TAG_MAP_VALUE);
    SAVE(3, &target[1], X86_SIM_TAG_STACK);
    SAVE(0, &target[2], X86_SIM_TAG_MAP_VALUE);
    SAVE(2, &target[2], X86_SIM_TAG_CODE);
    SAVE(10, &target[2], X86_SIM_TAG_PACKET);
    a = READ(1); b = READ(3);
    struct x86_sim_stack_value z0 = READ(0), z2 = READ(2), z10 = READ(10);
    CHECK(z0.tag == X86_SIM_TAG_SCALAR && z0.pointer == 0);
    CHECK(z2.tag == X86_SIM_TAG_SCALAR && z2.pointer == 0);
    CHECK(z10.tag == X86_SIM_TAG_SCALAR && z10.pointer == 0);
    CHECK(a.tag == X86_SIM_TAG_MAP_VALUE && a.pointer == &target[0]);
    CHECK(b.tag == X86_SIM_TAG_STACK && b.pointer == &target[1]);
    X86_SIM_L_STACK_VALUES_ERASE(2U * 8U, X86_WIDTH_64);
    X86_SIM_L_STACK_VALUES_ERASE_BYTES(10U * 8U, 8U);
    a = READ(1); b = READ(3);
    CHECK(a.tag == X86_SIM_TAG_MAP_VALUE && b.tag == X86_SIM_TAG_STACK);

    if (failures) return 1;
    puts("x86 stack cell tags ok");
    return 0;
}
