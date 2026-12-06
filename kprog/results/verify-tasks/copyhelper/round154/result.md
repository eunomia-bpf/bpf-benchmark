# Copy/fill continuation: invariant map-domain dispatch

2026-12-06, copyhelper155 continuing copyhelper154. Scope: x86 Tetragon requests post-fg2gAp and post-vGBOlO.

B at ccd00782f99a8956ffb416f961a2265f3868e5ad is refused: post-fg2gAp was loaded once; post-vGBOlO reused the identical indexed B with zero loads. The first stopping instruction is B21938, mapped by BTF to the numeric iterator for native P0x1340. Processed instructions: 16777217; frame: 496 bytes; total states: 1149954; max states per instruction: 24; peak states: 2396. The prior B at 75fd152ba7 keeps its refusal at B23844 / P0x1dc4.

Candidate 1293fd88984b9c57448f63795a58b18aafefde28 (Factor invariant map domains outside native copy iterators) adds 25 production lines and deletes 14, including one freeze evidence row. It selects invariant address-register tags before the iterator, preserves ordered load/register-write/store operations, and reconstructs index and counter from the unchanged count. Other domains retain decoded recovery. Design sentence: kprog/docs/design.md specifies a faithful ISA interpreter specialized to the target program, accepted or rejected through ordinary abstract-interpretation analysis.

Focused validation: emitted C matches native ordered copies in 32768 count/overlap cases, including the last loaded register. Predecessor checks pass: 12288 residual-count cases, five residual rejection cases, 94 scalar/pair rejection cases, 768 ordered transitions, and 11 helper-ABI cases. Python compilation and git diff whitespace checks pass.

Counts before and after this session's completed results: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. Candidate generation and its conditional verdicts are pending; no new acceptance is counted and no candidate is landed.

Background pipeline PID 134407; generation PID 134408; observed child 134440 and clang 134478 at 17:36 UTC. Started around 17:35 UTC. Expected output around 17:45 UTC, an estimate. Raw output: /workspaces/kprog-raw/copyhelper154/round155/; generation: gen/; load decisions, comparisons and context records: loads/; completion: pipeline.exit; process snapshot: processes.txt. Generation alone has the 6 GiB limit; guest loads run outside it. The pipeline compares each B to the ccd00782f9 B with bsame.py, stops on same or retained-index, and uses claim/add around one first load of a changed B.

Exact next step: after pipeline.exit exists, read run.log and loads/load-decisions-*.json, summarize any new guest log with coordinator/tools/vlog.py, and map its first stopping instruction if refused. Do not repeat claims or loads. If either named request gains, land with coordinator/wt.sh land copyhelper154. Otherwise retain the new verdict and instruction evidence, then save/drop with coordinator/wt.sh drop copyhelper154 when no process uses it. Remove compiler scratch after its step ends. The worktree /var/tmp/kprog-worktrees/kprog-copyhelper154 was created at 17:23 UTC and must be landed or dropped before 20:23 UTC (the reaper acts earlier). Both commits ccd00782f9 and 1293fd8898 remain in the shared object store; candidate.patch is retained in raw output.

Blocker for landing: candidate verdicts are not yet available. Worktree kept for the active generation and conditional loads; no new job or source change is needed until they complete.
