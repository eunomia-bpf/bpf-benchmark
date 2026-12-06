# xframe146 result

B at edbef7e09a for post-0s9h2j is refused: 16,777,217 processed,
first refusal B51055, rounded call chain 448 bytes, one .text helper.
xframe145 completed its single claimed load and index add successfully.
The standard checker is unchanged. No acceptance or production landing is added.

One full-run diagnostic of that B accounted for all 16,777,217 visits,
with zero probe read failures or out-of-range indices. It measured
P0x157b (POP RBX) at 1,330,896 visits and P0x1582 (POP R15) at 1,264,032;
their leading B sites were B51071 (95,064) and B51200 (38,304).
The profile leaves 9,405,973 visits unmapped. Evidence names all source mappings.
The terminal frame was 448+0 bytes. The compressed full capture stays in raw.
The first offline analysis exited 139; a second process analyzed the same
capture successfully. The diagnostic was captured once, without an index change.

Candidate 14775057bf defers raw full-width POP reconstruction until no valid
saved representative applies. Its raw fallback, narrow POP, POP RSP, SP
transition, retirement and final tag/value semantics are covered by focused tests.
It recovers edbef7e09a on current master as 99e5bd27a6; xframe145 was saved
and dropped. New delta: production +13/-7 lines, tests +6/-3, evidence rows +4.
Validation: 224 focused tests pass, including 491,520 saved-cell cases checking
raw evaluation once on fallback and zero times with a valid representative.

Counts before -> after (supplied application snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Background pipeline PID 466242 started 2026-12-06T21:57:16Z; generation estimate
2026-12-06T22:04:30Z, pipeline estimate 2026-12-06T22:06:00Z.
These estimates use the predecessor's 433.5-second generation. Outputs:
/workspaces/kprog-raw/xframe146/generation.exit, load.json, candidate-layout.json,
bsame.log, verdicts/ and pipeline.finished. Only generation has a 6 GiB
limit on CPUs 16-19; its conditional guest load uses CPUs 12-15 and 16 GiB.
The load driver compares against edbef7e09a, stops on same or claim 0/3,
loads claim 1 once, checks chain <=512 and one .text helper, then indexes.

Exact next step: inspect generation.exit and load.json, summarize verdicts
with coordinator/tools/vlog.py and verify index add. On named gain land
xframe146 with wt.sh land, then generate only the recovered list's still
refused requests. On refusal take the permitted diagnostic of the new B,
then change its measured leading group in a fresh continuation worktree.
On generation/layout error fix the reported cause. Do not repeat a finished
claim or load. Worktree /var/tmp/kprog-worktrees/kprog-xframe146 was created
near 21:55Z; land or save/drop before 2026-12-07T00:55Z (reaper acts earlier).
Compiler scratch /var/tmp/kprog-tmp/xframe146 remains in use. Raw logs remain
on PVC. No infrastructure blocker is present; only the background step remains.
