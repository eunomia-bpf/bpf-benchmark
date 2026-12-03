# Arm64 Tracee spill-tag memory-dependency diagnosis

This step traced the dynamic copy-source tag to earlier native loads and a
known scalar stack spill. Production changes: zero. Newly generated B: zero.
New verifier loads: zero. Retained objects were inspected without reloading.

| Application | Scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | post-BYpc61 and post-JKA8lH; retained verdicts | 0/2 | 0/2 |
| Tracee | five-request exploration-limit group; retained verdicts | 1/5 | 1/5 |

post-1Pr8DN retains acceptance. Other applications were untested. No census
ran. Both retained refusals are B120363, 16777217 processed instructions,
stack depth 440, from atrlimit14. vlog.py summarized both retained logs.

## Native and SSA chain

For post-BYpc61, the P0x4c84 base-tag PHIs %92700/%92703 inherit %92472/%92469,
then %91944. %91944 merges %90965 and %90080. Those tags come from P0x4b0c
(ldr x14,[x9+24]) and P0x4ac4 (ldr x14,[x24+24]). Their incoming base tags
are %89663 and %89660. ancestor-loads-native.txt and ancestor-loads-ir.txt
retain the instructions and SSA edges. post-JKA8lH-ancestors.txt independently
shows the same native instruction sequence at these addresses and P0x4c84;
its optimized copy-contract conjunct was not measured in this step.

Following these earlier tag producers reaches %6519, the reload of native
[sp+40] at P0x1678. P0x1460 stores x10 to that slot. In retained optimized
IR, lines 3063..3074 write %837 to stack word 5 and write tag byte 5 as
scalar sentinel 11 (12094627905536 = 11 << 40). At lines 8347..8389, %6501
reloads that packed tag word, extracts byte 5, and %6519 retains dynamic
alternatives. root-tag-writers-ir.txt and native-spill40.txt retain the
writer/reloader evidence.

## Memory dependency established

The LLVM 18 MemorySSA walker reports the %6501 private-tag reload as
MemoryUse(30447), clobbered by MemoryPhi({%6490,4303},{%6494,4304}).
4303 is the empty side-effect address-opacity assembly producing %6492.
4304 is the u64 load assembly producing %6496 with a memory clobber.
The preceding analogous load is 4302 (%6489). The walker skips the separate
volatile guest-stack load %6500 and points to this assembly merge instead.
root-memoryssa-walker.txt preserves the complete local dependency excerpt.

This identifies a concrete loss of compiler-visible spill metadata across
assembly memory effects. It does not prove every upstream source alternative
unreachable and does not classify either refusal as P-side. No scalar tag
was assumed and no generated program was changed.

The navigation script maps nearby stack dispatches only to locate earlier
regions; its heuristic edges are not a proof. The immediate PHI chain,
native instructions and local MemorySSA dependency above were read directly.

## Inputs and continuation

The inspected optimized IR and C remain the completed atrlimit17 artifacts:
/workspaces/kprog-raw/atrlimit17/post-BYpc61-contract.{ll,c}.gz.
Source: 3cdc25d8af0cb838afd7d2127b4096521fed777d plus its candidate.patch.
The retained generation/verification driver is
c6db3ef927932077af2c9cbe7b9507c483d222f9; no verification-tool code changed.
The current master observed during inspection was
7c3c53235eb335d52455551c55e0d4e4204802c9.

Exact next step: start from root-memoryssa-walker.txt, root-tag-writers-ir.txt,
and assembly-definitions.txt. In an atrlimit task worktree investigate the
memory effects of ARM64_SIM_L_ADDRESS_OPACITY and the offset load assembly
so private ghost tag facts survive while actual memory observations and
ordering remain faithful. Start with the known P0x1460/P0x1678 spill rather
than assuming P0x4c84 is scalar. Generate the affected pair only after a
faithful candidate exists, load each new B once, and check post-1Pr8DN before
landing a gain. Full application counts remain the coordinator census's job.

The full-function MemorySSA printers were terminated after their requested
root excerpt was captured; their rc files record termination. No complete
analysis-pass success is claimed. Raw outputs and scripts remain on the PVC.
No production change, task worktree, guest or diagnostic process remains.
