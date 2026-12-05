# Group catalogue and retained-layout recovery

The assigned grouped rematerialization step is incomplete. No production source changed, no candidate landed, no checker claim or load occurred, and no group frame delta has been measured. The task worktree is `/var/tmp/kprog-worktrees/kprog-xframe57`, based at 5a596aad97. Its packet-bounds compiler was built locally from that source; the shared build link was replaced by a task-local build directory before building.

| Application / pilot | Accepted before -> after | Retained frame / rounded chain |
| --- | --- | --- |
| Tracee / post-MtIuQx | 0/1 -> 0/1 | 640 / 640 B |
| Tetragon / post-6yvtCV | 0/1 -> 0/1 | 728 / 736 B |

These are named-pilot counts. Cohort sizes remain Tracee 19 and Tetragon 33. Application and cohort census counts were not refreshed. The frames and verdicts remain attached to the retained xframe52 B; no new B has a verdict here.

`groups.tsv` partitions all 80 xframe51 pointer-cell witnesses into five groups by store-source families: Tracee 26, 2 and 2 cells; Tetragon 48 and 2 cells. Full per-cell slot, alloca, store/load counts and source-family evidence is `/workspaces/kprog-raw/xframe57/groups.json`, derived from `/workspaces/kprog-raw/xframe51/post-{MtIuQx,6yvtCV}-provenance.json`. Every group includes memory-load dependencies and auxiliary reloads. A tag/path-specific reaching-definition recipe is still needed; these mixed families alone do not establish that reconstruction is impossible.

The xframe50 original-layout MIR named by the witnesses has been deleted. xframe52 scratch retains only its small private-cell fixture. xframe54's retained Tracee before/packed MIR belongs to blanket promotion 009b179f8f and has the 824 B layout. Using it for the requested retained-layout group comparison would mix different layouts.

The session started recovery of original-layout machine inputs from xframe54's retained frontend bitcode, using this worktree's unmodified `compile_simulator_from_frontend` path. This is a compiler-input recovery for the requested group experiments. It is not a fresh gen.py production candidate or a checker run. The driver records each request's compile seconds, frontend digest, compiler digest, source commit, commands, generation log and executable comparison against xframe52. No performance work occurred.

Background launcher PID 878760 started around 2026-12-05T13:10:38Z; `recovery-state.json` records its currently observed descendants. It uses CPUs 8-9, two compilation workers, and a 6 GB inherited virtual-memory limit for generation processes. There are no guest loads. Current compiler-build status is 0. Recovery is expected around 13:40Z-15:15Z, based on the retained compile durations; actual completion is unknown. Worktree expiry is approximately 16:02Z. Preserve it while recovery runs.

Outputs: `/workspaces/kprog-raw/xframe57/{recovery.log,recovery.finished,baseline-recovery/post-*/{recovery.json,generation.log,commands.jsonl,bsame.txt,trusted_x86.bpf.o}}`. Machine products are `/var/tmp/kprog-tmp/xframe57/post-*/trusted_x86.bpf.{before,packed}.mir`. The durable scripts are `recover.sh`, `recover.py` and `measure.py` under the same raw directory. `measure.py` adapts xframe54's per-function frame and rounded-call-chain measurement to the recovered objects. If `measurements.json` is absent after recovery, run `python3 /workspaces/kprog-raw/xframe57/measure.py` once; the driver was extended while its launcher was already active.

Exact next step: inspect each `baseline-recovery/post-*/recovery.json` and the completion marker; run measure.py if necessary. Compare recovered cell/alloca identities against groups.json before applying any group. In `kprog/x86/packet_bounds_ir.cpp` / `kprog/verifier_range_shaping.h`, derive a same-value immutable-base recipe at each selected tagged read using reaching definitions; preserve captured volatile input values. Apply groups in groups.tsv order and measure after each group, retaining only peak reductions. Baseline recovery has no source patch to land. A production change still needs task-worktree gen.py generation, bsame comparison and a first vindex claim/load/add when the full rounded chain fits 512 B. Land only after a named pilot acceptance, then generate the still-refused cohort. Keep every generation's compile time.

The prior xframe54 Tetragon compilation and its xframe56 collector were left unchanged. Its final-measurement file was absent during this session; its independently recorded worktree expiry remains about 13:59Z.
