xframe155 result

The completed xframe154 load is recorded without another claim or load:
post-0s9h2j, B at 8706ce3b8bfc, refused at the processing limit,
16,777,217 processed, first refusal B328324, frame 480+0 bytes,
rounded chain 480, 335,219 instruction slots, one .text helper.
Verification source commit: 42fcceacadeccb063f960d8a1beeaca6b036c403.
Every preceding verdict stays with its B.

The prior full-run diagnostic at d630d8db68 attributes 2,781,080 visits
to 73 map-lookup source groups. The leading group has 558,015 visits.
B328936-B328940 and B328960-B328964 contain repeated saved-cell prefix
clears. The specialized readonly map helper clears metadata before its
register clobbers invoke byte retirement. The latter does not change RSP
or the separate saved-cell metadata, so its second metadata clear is
redundant. The new candidate retains the first clear and all byte retirement.
Design specialization step 2 retains faithful instruction handlers.

Candidate commits in /var/tmp/kprog-worktrees/kprog-xframe155:
- da4842f2b9: recover saved-cell lowering for measured POP analysis.
- ec9ff3f709: recover exact constant POP tag normalization.
- 3cf86f1f7b: retire readonly helper saved-cell metadata once;
  production 5 additions / 3 deletions, tests 13 additions / 5 deletions,
  and one freeze evidence row.
Three targeted tests pass. The differential test compiles the actual
production readonly-helper macro under undefined-behavior instrumentation,
compares bytes, metadata, SP, helper result and call count for nine aligned
origins and three byte patterns, and checks retirement changes from two
to one. instruction-evidence.json retains the diagnostic and prior load.
The xframe154 worktree was saved and dropped, and its consumed compiler
intermediates removed. Its raw objects, logs and verdicts remain.

Counts before -> after (supplied snapshot; no new census or landing):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
No production change has landed and no new acceptance is claimed.

Pipeline PID 676121 started 2026-12-06T23:54:38Z, expected generation
completion about 2026-12-07T00:01:10Z and load completion about 00:02Z.
Outputs: /workspaces/kprog-raw/xframe155/generation.exit, generation.log,
load.json, bsame.log, claim.log, verdict-summary.log, verdicts/* and
pipeline.finished. Generation alone has a 6 GiB virtual-memory limit;
the 16 GiB guest runs outside it on CPUs 16-19. The driver compares against
retained B at 8706ce3b8bfc, stops on same, retained claim 0 or busy claim 3,
and loads a changed newly reserved B once before adding its verdict.

Exact next step: after pipeline.finished exists, read generation.exit,
load.json and verdict-summary.log. Never repeat its claim or load. If
post-0s9h2j gains, land xframe155 with wt.sh land, then generate only the
other named requests still lacking acceptance from the recovered 52-request
list. On refusal, record new instruction/frame evidence and save/drop
xframe155. If it remains at the processing limit, one permitted diagnostic
for the new B can measure its next leading source group. Remove consumed
compiler intermediates after the pipeline ends. Keep raw logs and B objects.
Save/drop or land before 2026-12-07T02:22:14Z; the 3-hour TTL ends
2026-12-07T02:52:14Z. No infrastructure blocker is recorded.
Only the running generation/load step remains; no idle session is retained.
