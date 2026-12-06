# xframe145 result

Candidate edbef7e09a25b476175baf3a5958b8b7d7ea0592 combines full-width saved-cell reads with final POP
transfers at the six measured epilogue sites P0x157b, P0x157c, P0x157e,
P0x1580, P0x1582 and P0x1584. It recovers saved e951bb6775 on current
master and selects the raw or saved typed representative in one cell-read
operation, normalizing the spilled-scalar tag there. The original SP
transition and retirement precede the destination write. Narrow POP and
POP RSP retain their byte-transfer behavior. The standard checker is unchanged.

Validation: 224 focused tests passed, including 491,520 fused-transfer
comparisons of all byte tags, byte and packed storage, stack boundaries,
offsets and raw values. New production delta relative to e951bb6775 is
20 added / 14 removed lines across the range header and local interpreter.
The remaining recovered compiler chain is included in this candidate.
No production change has landed and no new checker verdict exists yet.

Prior indexed B at e951bb6775 for post-0s9h2j remains refused:
16,777,217 processed, first refusal B332914, rounded chain 448 bytes.
The diagnostic measured B333083 at 122,545 visits and POP B333086 at
94,392 visits. Evidence remains /workspaces/kprog-raw/xframe144/.

Counts before -> after (supplied counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Background pipeline PID 399880 started 2026-12-06T21:34:19Z.
Estimated generation finish 21:40:29Z and pipeline finish 21:41:59Z,
based on the predecessor's 367-second generation; these are estimates.
Expected outputs: /workspaces/kprog-raw/xframe145/gen/, generation.exit,
load.json, candidate-layout.json, bsame.log, verdicts/ and pipeline.finished.
The process snapshot is processes.json. The generation process alone has
a 6 GiB limit on CPUs 16-19. The conditional guest load is outside that
limit on CPUs 12-15 with 16 GiB. load.py compares with xframe143's retained
B, stops on bsame same or claim exits 0/3, loads only claim exit 1 once,
checks <=512-byte rounded chain and one .text helper, and records with add.

Exact next step: inspect pipeline.finished and generation.exit, then
load.json. For a checker verdict summarize verdicts/*.log.gz using
coordinator/tools/vlog.py; record the verdict, processed count and first
refusal instruction. Verify the reported source commit, rounded frame
chain and index add. On named gain, land xframe145 using wt.sh land,
then generate only the recovered cohort's remaining refused requests.
On refusal, record its measured instruction evidence and save/drop the
candidate with wt.sh drop. On generation/layout error, inspect its short
error and fix forward. Never repeat a completed claim/load.

The active committed worktree is /var/tmp/kprog-worktrees/kprog-xframe145,
created near 2026-12-06T21:24Z; finish and land/drop before 2026-12-07T00:24Z
(the reaper acts earlier). Compiler scratch remains in use under
/var/tmp/kprog-tmp/xframe145 and is removed after generation. Raw logs
remain on PVC. There is no infrastructure blocker. This session ends
under COMMON.md's rule to hand off when only background work remains.
