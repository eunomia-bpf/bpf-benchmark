# Tracee pointer-difference request closure

The 15 named requests from `verify-baseline-20261202/groups.md` each have
a fresh retained B from frontend worktree `e9d0bfd40b5b840144b41f04541f06d8fba139a6` and received
one stock-verifier load through `kprog/verify` at
`90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`. The worktree and guest
`verify_guest.py` hashes match. The generator recorded its built-in second
attempt for `trace_ret_dup`; its retained source commit and diff match
the other requests. The shared `packet-bounds` binary was rebuilt at
00:34:13 UTC on 2026-12-03; the shared source change is
`eecf69fbc472c7a9a77463d76ad9468e11b806bf` (u32 probe-read argument widening).
`evidence.json` records that source delta, the worktree and changed source
blob IDs, the post-run binary digest and each generation receipt timestamp.
The generation tool retains no historical binary digests. Raw run: `/workspaces/kprog-raw/xptrdiff/`.
The baseline uses verifier tool `5645855f3c` and the retained B described in
`../../verify-baseline-20261202/README.md` (generator sources through `58195ec653`).

| Application | Requests | Accepted before | Accepted new B | Accepted lost |
|---|---:|---:|---:|---:|
| Tracee, named requests | 15 | 0 | 0 | 0 |

The retained baseline full-application count is 17/167. This task records
15 per-program loads; the coordinator maintains the current full-application
census. The change contains receipt data and zero production or test lines.

All 15 submitted native programs contain direct reads through scalar
addresses. The table names the P access in each program. `evidence.json`
records both the linked proof PC and the submitted P PC: every listed access
has a unique matching byte window in the submitted native input. The native
hashes, new B hashes, address-source instructions and verifier tails bind the
classification to each request. All baseline verdicts are refused for pointer
subtraction. The new B verdicts are 14 scalar-memory-access refusals and one scalar
helper-destination refusal; `programs.tsv` records each instruction and error. Thirteen new first
failures correspond directly to the P reads listed below. The two stack
destination cases have independent P reads, detailed after the table.

| Program | Before | New B | P proof PC | Submitted P PC | Scalar address source |
|---|---|---|---|---|---|
| `tracepoint__cgroup__cgroup_attach_task` | refused | refused | `0xc9c` | `0xc9c` | raw-tracepoint ctx[2] + 0xaf0 |
| `sys_enter_submit` | refused | refused | `0x30f9` | `0x30f5` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |
| `trace_set_fs_pwd` | refused | refused | `0x319b` | `0x3145` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |
| `trace_ret_process_vm_writev` | refused | refused | `0x229a` | `0x22aa` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |
| `trace_ret_dup2` | refused | refused | `0x229a` | `0x22aa` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |
| `trace_ret_vfs_read_tail` | refused | refused | `0x2c9a` | `0x2cac` | args_map value[0], via stack+8, +0x20 |
| `trace_ret_vfs_readv_tail` | refused | refused | `0x2c65` | `0x2c7b` | args_map value[0], via stack+0, +0x20 |
| `trace_ret_ptrace` | refused | refused | `0x229a` | `0x22aa` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |
| `trace_ret_dup3` | refused | refused | `0x229a` | `0x22aa` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |
| `uprobe_lkm_seeker_submitter` | refused | refused | `0xb13` | `0xb20` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |
| `trace_ret_dup` | refused | refused | `0x229a` | `0x22aa` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |
| `process_execute_failed_tail` | refused | refused | `0xb8` | `0xb8` | legacy current-task helper result + 0xd58 |
| `trace_commit_creds` | refused | refused | `0xeee` | `0xee6` | kprobe ctx+0x70 value, +0x8 |
| `trace_security_bpf_prog` | refused | refused | `0xdf9` | `0xdf9` | kprobe ctx+0x70 value, +0x4 |
| `trace_ret_arch_prctl` | refused | refused | `0x229a` | `0x22aa` | legacy current-task result stored in event_data_map+0x7dd0, reloaded, +0xd70 |

The legacy `bpf_get_current_task` helper returns `RET_INTEGER`
(`kernel/trace/bpf_trace.c:760-764`). Ordinary bytes read out of `event_data_map`
or `args_map` supply scalar values. Raw-tracepoint and kprobe context accesses
use the default scalar result type (`kernel/bpf/verifier.c:7795-7832`,
`kernel/trace/bpf_trace.c:1342-1367,1769-1775`, and
`include/linux/bpf.h:2983-2993`). Their sign tests establish no readable-object
type or bounds. The source windows and the kernel source/image identities are
in `evidence.json`.

For `trace_set_fs_pwd`, the actual new B failure is instruction 43817,
`bpf_get_current_comm`, with a scalar destination. The native destination is
reloaded from stack+0 at 0x3174 and advanced by 60 at 0x3178. The exact point
where the destination's pointer metadata is lost remains a separate
investigation. Its independently recorded P access at 0x319b reads through
the legacy current-task address reloaded from `event_data_map+0x7dd0`, plus
0xd70. That P-side access remains even if the helper-destination issue is fixed.

For `process_execute_failed_tail`, B is refused at the store corresponding
to native PC 0x1e5c. Its destination register was restored from native
stack+0x18 at 0x1c9c, after a map value pointer was saved there at 0x88. Its
exact metadata invalidation site is also open. The independently recorded
P access at 0xb8 reads through the integer-returning `bpf_get_current_task`
result plus 0xd58. This P access is distinct from the observed B store refusal.

The task reaches its P-side recording condition for all 15 requests. The
faithful-specialization requirement in `kprog/docs/design.md:104-107,134-137`
and the x86 P freeze keep the recorded accesses as they are. Acceptance needs
an authorized P-side access change. The two stack-destination observations are
available as B pointer-metadata follow-ups. The task worktree is dropped;
this receipt is committed through the required private-index procedure.

`logs.tar.gz` retains complete baseline and new verifier logs, generation
receipts and load commands. The 46 setup generation errors identify missing sparse
worktree dependencies before B was produced; the successful generation
receipts are separate. Generated B and proof objects remain under the raw
run directory. This task performs zero timing runs.
