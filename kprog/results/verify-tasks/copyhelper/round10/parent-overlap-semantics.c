#define main previous_semantic_cases
#include "kprog/results/verify-tasks/copyhelper/round9/scalar-copy-semantics.c"
#undef main
struct node { __u64 pad[3]; struct node *parent; __u64 hash_len; const __u8 *name; };
_Static_assert(offsetof(struct node, parent) == 24, "parent offset");
_Static_assert(offsetof(struct node, hash_len) == 32, "length offset");
_Static_assert(offsetof(struct node, name) == 40, "source offset");
int main(void)
{
    struct { __u8 first; struct arm64_sim_bpf_byte_span dest; } native, bulk;
    memset(&native, 'Z', sizeof(native));
    native.first = 'A';
    memcpy(native.dest.byte, "BCDE", 4);
    bulk = native;
    struct node parent = {.hash_len = 4ULL << 32, .name = &native.first};
    struct node child = {.parent = &parent};
    __u64 input[2] = {0, (__u64)(uintptr_t)&child};
    struct node *x19 = (struct node *)(uintptr_t)input[1];
    struct node *x11 = x19->parent;
    x19 = x11;
    unsigned len = ((x19->hash_len >> 32) + 1) & 4095;
    fault_start = fault_end = 0;
    __u64 result = arm64_sim_bpf_copy_scalar8(&native.dest, (uintptr_t)x19->name, len - 1);
    bpf_probe_read_kernel(bulk.dest.byte, len - 1, &bulk.first);
    int pass = result == ((4ULL << 8) | 'A') &&
        !memcmp(native.dest.byte, "AAAA", 4) && native.dest.byte[4] == 'Z' &&
        !memcmp(bulk.dest.byte, "ABCD", 4) && bulk.dest.byte[4] == 'Z';
    printf("parent-carried-forward-overlap\t%s\tnative_count=%llu\tnative_last=%u\tbulk_equal=%d\n",
           pass ? "pass" : "FAIL", (unsigned long long)(result >> 8),
           (unsigned)(result & 255), !memcmp(native.dest.byte, bulk.dest.byte, 5));
    return !pass;
}
