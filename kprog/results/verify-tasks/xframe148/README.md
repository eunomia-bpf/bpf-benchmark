# POP saved tag canonicalization, xframe148

B at 7b00f8a113 for post-0s9h2j is refused: 16,777,217 processed,
first refusal B332365, frame 456+0, rounded chain 480 bytes, one .text helper.
xframe147 completed one claimed load and index add (exit 0). This session
read that verdict without repeating its claim or load.

One permitted diagnostic of that B captured all 16,777,217 visits, with
zero probe read failures and zero out-of-range indices. Its leading direct
source group is POP at BTF line 5823: 1,104,573 visits; B332438-B332441
each have 136,368. B332444 compares the saved tag with 9. The full capture
is compressed at /workspaces/kprog-raw/xframe148/diagnostic/full-state.log.gz.
Unmapped and source-line-zero visits remain unattributed.

Recovered commits on current master: 6a47b8e9f4 (ab0c603584),
02b8616c2d (86aea95a1b), df71abf9ba (7b00f8a113).
Candidate dfce26ab13 canonicalizes every POP saved-cell tag using
 tag - 9 * ((tag + 7) >> 4), within its existing valid domain 1..9.
It retains tags 1..8 and converts spilled scalar tag 9 to scalar tag 0.
Production delta +3/-2, evidence +1. A standalone BPF compilation has
one conditional branch instead of two for the equivalent conversion.
All 224 focused tests pass, including 491,520 saved-cell cases.
An earlier test invocation lacked the sibling-module import path;
its 192-test/5-import-error result is recorded in test-invocations.json.

The general POP path and specialized path compute the same native value:
a valid active saved cell supplies its represented native value; otherwise
raw stack bytes supply it. The new arithmetic computes exactly the prior
tag mapping and leaves pointer bits, raw reconstruction, width, POP RSP,
SP advance and retirement operations in their prior order.
test_pop_saved_transfer covers every byte tag, offset, storage layout,
SP boundary and fallback evaluation count; test_pop_cell_restore compares
value, tag, SP and retirement against the original two-write reference.
Both pass on the recovered chain and the new candidate.

Counts before -> after (supplied snapshot; no new census or landing):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Background pipeline PID 502930 started 2026-12-06T22:24:51Z.
Generation estimate 2026-12-06T22:30:34Z; load estimate 22:31:10Z.
Outputs: /workspaces/kprog-raw/xframe148/generation.exit, bsame.log,
candidate-layout.json, load.json, verdicts/ and pipeline.finished.
Generation alone has the 6 GiB limit on CPUs 16-19; guest loads use
CPUs 12-15 and 16 GiB without that limit. The driver compares with the
retained xframe147 B before claiming and stops on same, retained or busy.
Reserved permits one load and index add; the driver requires a rounded
chain <=512 bytes and at most one helper in .text before claiming.

Exact next step: inspect generation.exit and load.json, summarize with
coordinator/tools/vlog.py, and check index add without another claim/load.
On a named gain land xframe148 with wt.sh land, then generate only other
named requests still refused from the recovered list. On refusal, preserve
its indexed verdict and use its permitted diagnostic for the next measured
group on current master. On generation/layout error fix that cause before
its first load. Candidate source remains in task worktree
/var/tmp/kprog-worktrees/kprog-xframe148, created near 22:20Z; land or
save/drop before 2026-12-07T01:20Z (the reaper acts earlier).
xframe147 was saved and dropped; completed predecessor and reconstruction
scratch was removed. Current generation scratch remains in use.
No infrastructure blocker is recorded. Only the pipeline remains.
