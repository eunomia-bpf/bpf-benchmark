# xframe147 result

B at 14775057bf for post-0s9h2j is refused: 16,777,217 processed,
first refusal B332679, frame 456+0, rounded chain 480 bytes, one .text helper.
xframe146 completed one claimed load and index add (exit 0). No repeated
claim or load of that retained B was made. The checker is unchanged.

One full-run diagnostic captured all 16,777,217 visits with zero probe
read failures or out-of-range indices. The direct BTF POP group at source
line 5823 has 1,513,677 visits; B332458-B332460 each have 136,368.
Leading mapped native calls P0x1563 and P0x1553 have 1,408,489 and
1,088,296 visits. Unmapped visits: 8,985,942. Native attribution stays
absent for unaligned source records. Full capture is compressed in raw.

Recovered chain: ab0c603584, 86aea95a1b. Candidate 7b00f8a113 finishes
POP saved-cell lookup at its unique matching index, selecting either its
valid representative or raw fallback immediately. It removes the carried
found flag across every POP site. Production delta +11/-9; evidence +2.
Validation: 224 focused tests pass, including 491,520 saved-cell cases.

The general POP path computes the same destination value as the specialized
path: a valid active saved cell supplies its represented native value;
otherwise raw stack bytes supply it. Spilled scalar tag 9 becomes scalar
tag 0; other valid tags retain their domains. Width, POP RSP, stack-pointer
advance and retirement preserve their prior order. test_pop_saved_transfer
covers tags, offsets, storage layouts and raw evaluation count;
test_pop_cell_restore compares value, tag, SP and retirement to reference.
These tests pass on both the recovered chain and the new candidate.

Counts before -> after (supplied snapshot; no new census or landing):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Background pipeline PID 484531 started 2026-12-06T22:12:14Z. Generation estimate
2026-12-06T22:18:04Z; pipeline estimate 2026-12-06T22:19:34Z.
Outputs: /workspaces/kprog-raw/xframe147/generation.exit, load.json,
candidate-layout.json, bsame.log, verdicts/ and pipeline.finished.
Only generation has the 6 GiB limit on CPUs 16-19; guest loads use CPUs
12-15 and 16 GiB without that limit. The driver stops on bsame same,
claim retained or busy, and performs one load and index add on reserved.
It checks chain <=512 and at most one helper in .text before claiming.

Exact next step: inspect generation.exit and load.json without repeating
claim/load. Summarize its verdict using coordinator/tools/vlog.py and check
index add. On named gain land xframe147 with wt.sh land, then generate
only the other named requests still refused from the recovered list.
On refusal, take the permitted diagnostic of the new B, then change its
measured leading group on current master with the saved chain. On a
layout/generation error fix the reported cause before the first load.
Worktree /var/tmp/kprog-worktrees/kprog-xframe147 was created near
2026-12-06T22:07Z; land or save/drop before 2026-12-07T01:07Z (the reaper
acts earlier). xframe146 was saved and dropped. Compiler reconstruction
scratch was removed after mapping; generation scratch is still in use.
No infrastructure blocker is recorded; the pipeline is the remaining step.
