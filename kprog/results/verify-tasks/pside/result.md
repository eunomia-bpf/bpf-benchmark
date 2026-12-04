# Physical skb audit continuation

This step remains incomplete. Production commits: none. New generations: 0.
New loads: 0. No generation, load or guest process was started. No P or B
source was changed. The empty task worktree is dropped at closeout.

The four physical-context Tracee requests retain refusal under the pside7
source correction 19a5fb6e36: post-Kz5ys3 and post-v5OkZx at B64 (62
processed, stack128); post-Xpuai5 and post-l4q9XW at B96 (86 processed,
stack136). The final whole-P classes remain unresolved. Their refusal
identifies a typed-field width boundary, with no established native
allocation-bound counterexample.

New primary evidence: both target BTFs have sk_buff size232, the real sk
pointer at24, mark/reserved_tailroom at168, inner_protocol/inner_ipproto at172
and inner_transport_header at174. P reads bytes168..175. The interval is
inside the skb object. P then passes the nonzero word to bpf_sk_fullsock:
x86 P0x28 read -> P0x2f/32 null branch -> P0x38 call; arm64 P0x28 read ->
P0x2c null branch -> P0x30 call. The helper requires ARG_PTR_TO_SOCK_COMMON.
Ordinary source.bpf.o is a raw bpf_insn array, not an ELF; its first35
instructions are decoded in pside8-instruction-evidence.txt. Its offsets88
and168 are public __sk_buff family and sk, unlike P's physical fields.

Next step: resolve the complete admitted physical skb path to the guard
low32(skb+88) in {2,10}, including the lifetime of _sk_redir relative to
cgroup ingress/egress. Start with pside8-layouts.json,
pside8-instruction-evidence.txt and raw pside7-entry-runtime.txt. A
strparser bit setter is not by itself such a path. If a faithful recovered
8-byte scalar read is needed, implement it in the memory-shaping pass of
kprog/verifier_shaping.py (x86 fault_recovered_load and Arm64CallReturnShaping.append),
preserving bytes168..175 and the next helper's type requirement; generate,
bsame, claim and load each changed B once. Do not substitute public sk
bytes or cast the physical scalar word into socket provenance.

The other58 inventory entries keep their retained records and pending
questions. Start with pside8-inventory.tsv and raw pside7-audit.json. Counts
are the 62-request retained snapshot, not new master census measurements:
x86 Tetragon0/17, Tracee0/15, Cilium3/8, OTel0/1; arm64 Tetragon0/15,
Tracee0/6, unchanged before/after. The in-progress xcensus18 fixed-master
snapshot has pending-load rows and does not replace these retained records.
No final unsafe-P classification is added in this step.
