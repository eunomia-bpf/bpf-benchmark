# Compared iterator frame interval

xframe168 implemented the compared-iterator spill lowering; validation is running.
No production change landed. Candidate HEAD 632b88c3a40e67d674f7fcab76a45f8941c0ca4c.
Restored candidates: 2d4d1494da, efd48a0f9a, e411dcdbec.
New candidates:
37797bcd90 Preserve compared scalar intervals in packed frame stores.
45ecffea81 Retain shared-edge storage when refining private scalar spills.
9a1ec15a18 Split shared comparison edges for identical scalar spill refreshes.
632b88c3a4 Keep machine document terminators after comparison edge blocks.

Native count proof: 0x13cb masks ESI with 0xfff; 0x13ed/0x13f0 enter
this loop only at count >=8. The eight-byte loop establishes iterator 0..510
(count>>3 is 1..511), byte offsets 0..4080. The previous B at 6d789e5e7a
stores into packed fp-312 at B48826 before comparison B48827, losing the
refined 0..510 interval on reload B48675; refused B48683, processed 87992,
frame 448 B. That earlier verdict remains recorded.

The lowering keeps the original scalar store and refreshes its identical
value on the compared taken edge. A shared successor receives an edge block,
so other incoming frame values remain unchanged. No runtime check is added.
Focused checks pass: unique/shared edges, source liveness, MIR document end,
and 24 interpreted original/transformed CFG executions preserve registers
and frame. First generation was interrupted before B/claim/load to correct
the document terminator; its logs are retained.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Running pipeline PID 1078527; generation is limited to 6 GB, loads are not.
Expected finish about 04:00 UTC. Raw output /workspaces/kprog-raw/xframe168/.
Generation: generation.exit, generation.log, gen2/<request>/trusted_x86.bpf.o.
Then load.py compares against retained xframe166 B with bsame.py, claims,
loads changed B once only when reserved, adds its verdict, and runs vlog.py.
Expected outputs: load.exit, load.json, verdict-summary.log, verdicts/.
Verify source: 42fcceacadeccb063f960d8a1beeaca6b036c403.
Worktree remains active for that job: /var/tmp/kprog-worktrees/kprog-xframe168; TTL at most 3 hours.

Exact next step: read generation.exit and load.exit/load.json; if generation
failed, correct the measured error before one generation of the corrected
candidate. If a verdict exists, record only verdict, processed count, first
refusal index and frame, and map the new compared-edge spill interval.
Land with wt.sh land xframe168 on a named acceptance; otherwise save/drop
with wt.sh drop xframe168 after recording the measured cause. Refresh the
receipt with record.py, then commit it with csub/commit.sh. Finish or drop
before the worktree TTL. Clean only this task's scratch after use.
Blocker: candidate verdict pending; no infrastructure blocker recorded.
