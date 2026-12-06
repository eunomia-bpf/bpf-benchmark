Copy/fill spill lifetime, round 105

Restored the saved candidate chain in /var/tmp/kprog-worktrees/kprog-copyhelper105: 840ed48215 (guarded register-count copy), a488977b81 (original-entry guard), and 3efe1c878d (exit-index reconstruction). These restore d8e02d8c83, 1138793784 and f0804dedd9 onto 17537cefa5; none is landed by this round.

Candidate production commit 8c701e32261ef7bb99fa036d79812d9f448fb73a removes adjacent private eight-byte spill reload/store identity pairs only when the loaded register is dead locally and in every successor. It adds 37 production lines and one freeze-open evidence row. Test commit 5852c0ae4d adds 30 test lines: all eight cases pass, covering local and successor liveness, redefinition, cell/register mismatch and volatile accesses. This follows design.md: simulator 在编译期针对这份数据做特化. Source semantics, checker and loader stay as recorded.

Measured instruction evidence: the retained f0804dedd9 B was refused at B364 after 328 processed instructions, an eight-byte R3 write at fp-520 between P 0x176 and P 0x17c. Selected MIR maps that write to original spill cell 327 in bb.16, packed cell 345, then final cell 64 at offset -520. R3 comes from a volatile 64-bit kprog_unspecified_input load in bb.14 after P 0x14f's helper call. Its first reachable read is bb.2492's reload/store identity pair of cell 327. The local change removes ten such pairs, including bb.2492. A forward walk before the change visits 1,734 block states with one read and four overwrites; after removing identity pairs it visits 5,483 block states with two later reads (bb.3803 and bb.10805) and six overwrites. Those reads keep their full width; no volatile input is recomputed. instruction-evidence.json and the raw region/context records preserve this mapping.

Running jobs at 2026-12-06T02:51Z (no new verdict recorded yet):
- PID 371183: six-GB frame probe, /workspaces/kprog-raw/copyhelper105/probe.py; expected finish about 03:00Z. Outputs probe-summary.json, probe-lowering.json and probe.log in the same raw directory.
- PID 371799: pipeline.sh, generation followed by each request driver, /workspaces/kprog-raw/copyhelper105/; expected finish about 03:10Z. Generation alone has the six-GB limit; guest loads run outside it. Outputs generation.exit, gen/*/gen.json, load-0.exit, load-1.exit and loads/ request comparisons, claims, indexed records and checker logs. The driver compares against the retained copyhelper103 B with bsame.py and stops on same B, retained verdict or busy claim. Only a reserved changed B gets its first load and index add.
The generation/verification source is 5852c0ae4d. The worktree remains available to these jobs and must be landed or saved/dropped within its three-hour TTL (created about 02:41Z).

Counts before -> after (retained receipts; no new census or verdict):
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Exact next step: read probe-summary.json, generation.exit, both load exits and loads/*.results.json. Summarize each actual checker log with vlog.py; retain every indexed verdict. If the named requests gain, land copyhelper105 with wt.sh land and commit the completed verdict receipt. Otherwise record the measured frame and first refusal, save/drop the worktree and keep its committed candidates. If the frame remains 520 bytes, trace the remaining bb.3803/bb.10805 R6 loads and their successor consumers before changing this live range further. Preserve generation records and compress retained machine IR before deleting compiler scratch. This session ends with only the two jobs remaining, as required by the lane's no-wait rule. Landing blocker: candidate frame and indexed verdicts are pending.
