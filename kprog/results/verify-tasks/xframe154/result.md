# xframe154 result

The prepared xframe153 analyzer completed once. All 16,777,217 visits are
accounted for; the indexed refusal at d630d8db68 remains unchanged:
post-0s9h2j, B328969, processing limit, frame 464+0 bytes, rounded chain 480.
Native POP restoration accounts for 6,839,435 visits across 111 source groups;
native map-lookup calls account for 2,781,080. The leading attributed source
group has 1,056,912 visits. B329149-B329153 implement its five-operation
saved-scalar tag normalization. No-source-line groups account for 2,897,251.
P-region-evidence.json retains candidate native PCs for repeated source text.

Candidate commits in /var/tmp/kprog-worktrees/kprog-xframe154:
- 5225449d2039: recover d1e2b1bef0, 44bf7f7e38 and 74abdd6277 on current master.
- 8706ce3b8bfc: exact constant lookup for POP tag normalization (5 additions,
  3 deletions including the freeze evidence row). Tags 1..8 retain their
  values, saved scalar 9 becomes register scalar 0. The existing valid-tag
  predicate and raw-byte selection are preserved. Design specialization step 2.

Checks: 226 recovered regression tests pass, including the exhaustive
491,520-case POP transfer check; the focused POP/saved/frame subsets passed
5/3/102 tests. A standalone clang-18 comparison gives both normalizers 15 B
slots; whole-program B and its checker result are pending. No gain is claimed.

Counts before -> after (supplied snapshot; no landing or new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

The generation/load pipeline is running as PID 650495 (started about
2026-12-06T23:40Z, expected generation completion about 23:46Z and load
completion about 23:49Z). Outputs: /workspaces/kprog-raw/xframe154/,
generation.exit, generation.log, load.json, bsame.log, claim.log,
verdict-summary.log, verdicts/*, pipeline.finished. Generation alone has a
6 GB virtual-memory limit; the 16 GiB guest runs outside it, on CPUs 16-19.
The driver compares against the retained d630d8db68 B, stops on bsame same,
retained claim 0 or busy claim 3, loads reserved claim 1 once and adds its
verdict to the shared index. Its verification-source commit is recorded in
load.json. No accepted request is generated or loaded.

Exact next step: when pipeline.finished exists, read generation.exit and
load.json, then the short verdict-summary.log. If this named request gains,
land xframe154 with wt.sh land and generate only the other named requests
still lacking a retained acceptance from the recovered 52-request list.
If it remains refused, record the new B instruction evidence and save/drop
xframe154 with wt.sh drop. The candidate worktree was created about 23:31Z:
land or save/drop before 2026-12-07T02:01Z (three-hour TTL ends about 02:31Z).
Remove compiler intermediates only after their consumer finishes. Raw logs
and indexed verdicts remain. There is no infrastructure blocker; the next
step depends on the active generation/load output. No idle session remains.
