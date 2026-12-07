xframe156 result

Recorded xframe155's completed first load without another claim or load:
post-0s9h2j, B at 3cf86f1f7b7d, refused at the processing limit,
16,777,217 processed, first refusal B327815; frames 488+0 bytes,
rounded chain 512, 334,885 instruction slots, one .text helper.
Verification source commit: 42fcceacadeccb063f960d8a1beeaca6b036c403.
The refusal remains indexed with that B and generating commit.

The latest full-run diagnostic is B at d630d8db68fb, 16,777,217 visits.
Its three largest attributable P regions are POP restoration 6,839,435
(40.766%), other P lowering 3,704,723 (22.082%), and map-lookup calls
2,781,080 (16.577%). Unattributed instructions account for 2,897,251
(17.269%). The leading POP group has 1,056,912 visits, with 89,998 visits
each at B329144-B329148. instruction-evidence.json preserves the measured
instruction records. These shares describe the diagnostic's B only.

Recovered candidates in /var/tmp/kprog-worktrees/kprog-xframe156:
- a1d0979b20: recover saved-cell lowering for measured POP analysis.
- 7b7aed014e: recover exact constant POP tag normalization.
- ace68b1668: recover single readonly helper metadata retirement.
- 58d7809021: restore saved scalar POP tags directly;
  production 7 additions / 5 deletions, plus one freeze evidence row.
Design specialization step 2 retains faithful instruction handlers.
The new POP implementation separates saved scalar tag 9 from pointer tags
1..8, restoring scalar tag zero directly and preserving pointer tags,
without the variable-shift lookup. Invalid tags retain the raw-byte read.
The existing exhaustive transfer test passes 491,520 combinations of tags,
stack offsets, SP origins and values in packed and unpacked storage.
The final-cell POP differential check also passes; both use undefined-
behavior instrumentation. No new refusal condition or runtime check is added.
The completed xframe155 worktree was saved/dropped, its compiler intermediates
removed, and all raw objects, logs and recorded verdicts retained.

Counts before -> after (supplied snapshot, no new census or landing):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
No production change has landed and no new acceptance is claimed.

Pipeline PID 698155 started 2026-12-07T00:06:24Z. Expected generation
completion about 00:12Z and load completion about 00:13Z.
Outputs under /workspaces/kprog-raw/xframe156/: generation.exit,
generation.log, load.json, bsame.log, claim.log, verdict-summary.log,
verdicts/*, load.exit, pipeline.finished. Generation alone is limited to
6 GiB; the 16 GiB guest runs outside that limit on CPUs 16-19.
The driver compares against retained B at 3cf86f1f7b7d, stops on same,
retained claim 0 or busy claim 3, and loads a changed reserved B once.

Exact next step: when pipeline.finished exists, read generation.exit,
load.json and verdict-summary.log. Never repeat its claim or load.
If post-0s9h2j gains, land xframe156 with wt.sh land, then generate only
other named requests still lacking retained acceptance from the recovered
52-request list. On refusal, record its instruction/frame evidence and
save/drop xframe156. A processing-limit refusal permits one diagnostic for
this new B to measure its leading instruction groups. If generation fails,
correct that missing step without regenerating any retained accepted B.
Remove consumed compiler intermediates when the pipeline finishes.
Land or save/drop before 2026-12-07T02:33Z; TTL ends about 03:03Z.
No infrastructure blocker is recorded. The generation/load job is running;
no idle session is retained.
