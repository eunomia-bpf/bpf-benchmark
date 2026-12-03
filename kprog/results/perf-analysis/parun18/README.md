# arm64 run 18: helper representation and binding coverage

Run 18's eight phase logs record a completed baseline followed by a native-call
alignment exception. Each application has two oops and zero post-REJIT numbers.
The located cause is the historical P's numeric helper calls passing unchanged
through a linker that binds named CALL26 relocations. The retained compatible
rebuild already supplies named calls for all four applications.

This task read existing logs, disassembly, object inventories, linker source and
link receipts. Its only repository changes are this receipt and [audit.txt](audit.txt).
The audit's source snapshot is c44616c3546439a569a4f9fc50bf92744dd3d2c9.
Analysis scripts and original output are retained at `/workspaces/kprog-raw/parun18/`.
All timing numbers stay at their existing run IDs.

## Exact failure sites

The eight [phase logs](../../arm64-spark-run18-20261202/logs/) each contain
`measurement_done baseline ok`, `rejit_skipped`, then the alignment exception.
The existing [linked disassembly](../../arm64-spark-run18-20261202/cause-link.txt)
and [cause analysis](../../arm64-spark-run18-20261202/cause.md) locate these calls:

| Application | Entry | Linked P instruction | Target | Logged LR, both phases |
|---|---|---|---:|---:|
| OTel | read_task_struct | +0x28: blr x8 | 1, map_lookup_elem | +0x60 |
| Cilium | cil_xdp_entry | +0x94: blr x8 | 1, map_lookup_elem | +0xcc |
| Tetragon | event_exit_acct_process | +0x1c: blr x8 | 14, get_current_pid_tgid | +0x54 |
| Katran | balancer_ingress | +0x50: blr x20 | 1, map_lookup_elem | +0x88 |

The logged target registers contain these immediate IDs. With the recorded 0x34
wrapper, `LR = 0x34 + P call offset + 4` matches all eight traces. Map GOT
relocations bind the map argument independently; none of these BLR instructions
has a named helper CALL26 relocation. Source at root i's
5aac302f8b5727f564252445d048fffe06724447 shows the named-call binding in
`kprog/x86/native_lab/native_link/src/main.rs:2373-2507`, the existing BLR path
at :2572-2576, and ordinary instruction copying at :2699-2700.
The old numeric calls therefore retain addresses 1 or 14 after linking.

## Complete existing object and link records

The run-18 [119-file inventory](../../arm64-root-i-prev-20261202/receipt/native-bpf-arm64.sha256)
exactly equals the compatible rebuild's
[root-before.sha256](../../arm64-root-i-prev2-20261202/root-before.sha256),
comparing path-to-hash dictionaries. This ties the complete before-call census
to run 18's inputs, including the four applications' 101 native objects.
The columns below come from the retained
[before census](../../arm64-root-i-prev2-20261202/before-calls.tsv),
[after census](../../arm64-root-i-prev2-20261202/after-calls.tsv), and two link TSVs;
this task recalculated their totals.

| Application | Objects before / after | BLR before / after | CALL26 before / after | Manifest entries before / after | Two-step links before / after |
|---|---:|---:|---:|---:|---:|
| OTel | 1 / 1 | 4796 / 0 | 5 / 4641 | 26 / 26 | 26 / 26 |
| Cilium | 8 / 8 | 3161 / 0 | 0 / 3007 | 89 / 85 | 89 / 85 |
| Tetragon | 88 / 88 | 86271 / 0 | 439 / 60046 | 93 / 93 | 93 / 93 |
| Katran | 4 / 4 | 103 / 0 | 3 / 108 | 3 / 3 | 3 / 3 |

Every manifest entry in each column linked in proof and kernel modes. BLR counts
cover all register-indirect calls in complete input objects; CALL26 counts cover
helper and other named calls. They are instruction/relocation counts.
Cilium's four additional historical entries are `tail_nodeport_ipv4_dsr` in
bpf_host twice, bpf_lxc and bpf_xdp; the compatible recipe omits ENABLE_DSR.
Its 85-entry manifest matches root i's. The object-wide Tetragon census also
includes bpf_execve_event_v310.native.o, whose two __kprog_core_poisoned relocations
remain recorded and whose generated manifest contains zero entries.

The compatible [570 invocation records](../../arm64-root-i-prev2-20261202/link-invocations.jsonl.gz)
contain these complete-symbol candidate counts, allowing multiple candidates for
truncated names:

| Application | Proof calls / successes | Kernel calls / successes | Distinct external call names in selected proofs |
|---|---:|---:|---:|
| OTel | 30 / 30 | 30 / 30 | 14 |
| Cilium | 99 / 99 | 99 / 99 | 32 |
| Tetragon | 153 / 153 | 153 / 153 | 25 |
| Katran | 3 / 3 | 3 / 3 | 8 |

The [285 called-name records](../../arm64-root-i-prev2-20261202/called-kernel-symbols.json)
resolve every selected external name through the guest kernel's System.map or
the existing bpf_tail_call inline expansion. This task checked all recorded
function targets against that map; its SHA256 is
`66d7c50b9a12a348abffdc431173c13e2173bdbd7d00504122d8e09b08212995`,
equal to the rebuild's source-inputs.json. Contextual aliases include
bpf_get_prandom_u32 -> bpf_user_rnd_u32, bpf_fib_lookup -> bpf_skb_fib_lookup or
bpf_xdp_fib_lookup, and bpf_get_func_ret -> get_func_ret.
All four crashing entry symbols have successful proof and kernel records in
this compatible set. Map addresses in those offline links are stand-ins;
lookup/update-site and constant-value plan data come from the guest.

## Existing remedy, optimization opportunity and remaining material

The compatible product was already recorded in 6fce2d0251: historical application
C and three computation headers compiled with root i's recipe and ABI headers.
Its 101 objects contain zero BLR, and helper names reach the existing binding
path. The matching native-helpers.h declares external named helper functions and
function-like call macros. This addresses the located representation mismatch.

Named map_lookup_elem relocations also expose the existing map-specific binding
and array lookup inlining at main.rs:2437-2477. Named get_current_task calls expose
the existing MRS SP_EL0 expansion at :2424-2429. These are the design's existing
link-time binding/inlining opportunities. The offline stand-in map plans provide
no measurement of their per-application timing contribution. Run 18 itself has
zero post numbers from which to calculate a slowdown or speedup.

The full guest link plan and executable-memory dump were not retained in the
phase logs. The diagnostic linked blobs were removed after disassembly was saved;
the run-18 root was replaced by the compatible root, which was later removed as
a rebuildable product (cleanup-log.md:678-690). The committed before-BLR contexts,
hashes, per-entry records and all eight phase logs remain available. They locate
the reported call failures and establish the compatible products' recorded
CALL26 binding coverage; stock-verifier acceptance counts come from kprog/verify.

The remaining investigation is the separate historical per-call gap in the
already recorded runs. This run's helper incompatibility has an existing compatible
build and later run-19 receipts. The present offline task is complete.
