# Cilium refusals that end in "invalid mem access 'scalar'" (replay 2026-12-01, 52 programs, 8 symbols)

Source: the 135-program Cilium replay on the e7443c360b image tar; per-program rows
(symbol, failing instruction, defining instruction) in cilium-scalar-refusals.json.

| Group | Programs | First failing load | Side |
|---|---|---|---|
| jiffies_64 | 37 (cil_lxc_policy 2, tail_handle_ipv4 2, tail_handle_ipv4_from_netdev 9, tail_handle_snat_fwd_ipv4 9, tail_ipv4_ct_egress 2, tail_ipv4_ct_ingress 2, tail_nodeport_nat_ingress_ipv4 9, tail_nodeport_rev_dnat_ipv4 2) | `r1 = 0xffffffffba009a00; r1 = *(u64*)(r1+0)` (kallsyms address of jiffies_64, then a plain load) | B-side |
| kernel pointer chain | 15 (tail_ipv4_policy 2: `r3 = *(u64*)(r3+32)` then `*(u16*)(r3+0)`; tail_ipv4_to_endpoint 2: `r2 += 12` on a loaded pointer; tail_nodeport_nat_egress_ipv4 9: `r2 += 36`; tail_handle_ipv4_cont 2: `r4 += 4`) | a load through a pointer that was itself read from kernel memory (skb->sk and its fields) | P-side |

jiffies_64: the eBPF program calls bpf_jiffies64; P reads the symbol directly
(vendor/bpf/native-helpers.h: `*(const volatile u64 *)jiffies_64`, a relocation
to the kernel symbol). The proposed typed kernel-symbol access is not available
on the one kernel: its BTF holds 776 VARs, all per-CPU or static, and none for
jiffies_64, so a typed ksym would not resolve at load. The helper returns the
same datum, so B reads it with the helper the source program uses. Rule:
packet_bounds_ir.cpp rewrites an eight-byte asm read of exactly the declared
ksym jiffies_64 to a bpf_jiffies64 call (check_jiffies_helper.py: 7 synthetic
cases, 2 positive, 5 negative, and 5 retained real requests with 11/6/6/6/3
rewritten reads and equal helper counts in B).

Kernel pointer chain: P loads a pointer from kernel memory and dereferences it
with plain loads and no fault fixup, where the eBPF source goes through BTF
typed accesses (or probe-read). Per the coordinator decision B stays faithful
to P, so this is a finding about P (an arm64/x86 P change for fault fixups or
typed access is a separate task).
