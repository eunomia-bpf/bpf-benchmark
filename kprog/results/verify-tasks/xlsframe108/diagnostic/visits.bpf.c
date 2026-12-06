#include <linux/bpf.h>
#include <linux/ptrace.h>
#include <bpf/bpf_helpers.h>
struct { __uint(type, BPF_MAP_TYPE_ARRAY); __uint(max_entries, 1048580);
 __type(key, __u32); __type(value, __u64); } visits SEC(".maps");
static __always_inline void add(__u32 key) {
 __u64 *v = bpf_map_lookup_elem(&visits, &key);
 if (v) __sync_fetch_and_add(v, 1);
}
SEC("kprobe/do_check") int count_visits(struct pt_regs *ctx) {
 char comm[16];
 if (bpf_get_current_comm(comm, sizeof(comm))) return 0;
 if (__builtin_memcmp(comm, "verify-b", 9)) return 0;
 __u32 index = 0;
 if (bpf_probe_read_kernel(&index, sizeof(index), (void *)ctx->r13)) {
  add(1048576); return 0;
 }
 if (index >= 1048576) { add(1048577); return 0; }
 add(index);
 __u32 key = 1048578;
 __u64 *last = bpf_map_lookup_elem(&visits, &key);
 if (last) *last = (__u32)ctx->rdx;
 return 0;
}
char LICENSE[] SEC("license") = "GPL";
