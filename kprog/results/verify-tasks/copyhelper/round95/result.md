Copy/fill candidate verdicts, round 95

The copyhelper94 final pipeline completed: generation, frame measurement, and both load drivers each exited 0. The generated B and verification tooling are from 29c24ce75f9cd975968dff05a5b2293610c53541. Its integrated frame measurement is 512 bytes; both request objects use a 512-byte kprobe/trusted frame.

Both named requests remain refused. Each final B differs from its round94 baseline according to the recorded bsame.py comparisons. post-fg2gAp reserved index key 298fac224b088f48ad2aa4938ef23d4b8b1494d89372ea7fd3ebd5428f7d15bb and received one first load in round94. post-vGBOlO matched the same indexed B and context and reused that refusal with zero loads. This session generated zero B and performed zero loads. The indexed bytecode digest is 80bb900dee92467f887138ea6d4b256bf0ece8202475de63defa91fa9fa36219.

The first refusal is B576408: R2 max value is outside of the allowed memory range. The checker processed 1,651,603 instructions and recorded stack depth 512. evidence.json retains source/tool provenance, object hashes, contexts, comparisons, load decisions and the indexed record. The compressed checker log, load result and vlog-summary.txt are retained with this receipt. Earlier verdicts stay attached to their original B and commits.

The three production candidates remain unlanded:
- 4924ace1d7 Recover width-preserving frame storage candidate.
- 3ef5394fca End full-width helper output lifetimes at their definitions.
- 29c24ce75f Remove unreferenced private cells after scalar reconstruction.

wt.sh drop copyhelper94 saved the candidates and removed the worktree at 2026-12-06T00:46:17Z. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper94-20261206T004617Z/. The existing round94 receipt is already committed in 7a4b3c1852; this receipt completes its pending final-verdict step. No production change landed.

Retained counts before -> after (round93/round94 basis; no new census): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2.

Exact next step: recover the saved candidate through 29c24ce75f in the next authorized task worktree. Inspect the source operation and lowered value-interval propagation that feed R2 at B576408, using the retained final B and checker log. Establish whether the source operation satisfies its memory bound before changing lowering; keep a genuine semantic refusal recorded as refused. A semantics-preserving correction then generates only these two still-refused requests, compares with the round94 final objects using bsame.py, claims each changed B, and loads a newly reserved B once. The measured frame is already 512 bytes.

Cleanup: removed 56 completed compiler products totaling 1,855,975,624 bytes from /var/tmp/kprog-tmp/copyhelper94. Preserved 48 scratch records under /workspaces/kprog-raw/copyhelper95/scratch-records/. cleanup.json lists every removed product and preserved record. All generated B, raw logs, results, measurements and saved source patches remain on /workspaces.

Blocker to landing: both named requests retain a value-interval refusal at B576408. No background jobs remain from this task; predecessor PIDs 177690 and 177787 have exited.
