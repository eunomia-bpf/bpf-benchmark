#include <linux/bpf.h>
#include <linux/ptrace.h>
#include <bpf/bpf_helpers.h>
struct {
 __uint(type, BPF_MAP_TYPE_ARRAY);
 __uint(max_entries, 1048576);
 __type(key, __u32);
 __type(value, __u64);
} visits SEC(".maps");
SEC("kprobe") int count_visit(struct pt_regs *ctx) {
 char comm[16]; __u32 index;
 if (bpf_get_current_comm(comm, sizeof(comm))) return 0;
 if (comm[0]!='v'||comm[1]!='e'||comm[2]!='r'||comm[3]!='i'||
     comm[4]!='f'||comm[5]!='y'||comm[6]!='-'||comm[7]!='b'||comm[8]) return 0;
 if (bpf_probe_read_kernel(&index, sizeof(index), (void *)ctx->r13)) return 0;
 __u64 *n=bpf_map_lookup_elem(&visits,&index);
 if (n) __sync_fetch_and_add(n,1);
 return 0;
}
char LICENSE[] SEC("license")="GPL";
