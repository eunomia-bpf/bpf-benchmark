Copy/fill masked snapshot candidate, round 111

Restored the seven saved commits through e671b53ab0 into the authorized detached task worktree /var/tmp/kprog-worktrees/kprog-copyhelper111. Candidate 9a5369f651 reconstructs private ADD/AND snapshots at reloads from an unchanged root. The existing dominance, unique-definition, and cyclic-root rejection proofs remain in place. Arithmetic operations retain their original order. Production change: kprog/verifier_shaping.py, 39 changed lines (24 additions, 15 deletions), plus one freeze-open evidence row; test: 46 added lines. The design reference is step 2's faithful specialization of I to P before the standard checker.

The arithmetic-ordering/root tests and all 11 retained register-count provenance cases passed. The existing scalar interval analysis returns no RAX fact at P0x4466, P0x4468, P0x446c or P0x446f; tail-static-analysis.json records that analysis. No byte-tail lowering has been changed yet. The extra private cell has not yet been identified in the candidate's machine representation, and the frame reduction is not yet measured.

Pipeline PID 461635 (generation driver PID 461636) is running from the detached worktree. Outputs: /workspaces/kprog-raw/copyhelper111/pipeline.log, generation-0.log, generation-1.log, generation-{0,1}.exit, load-{0,1}.log, load-{0,1}.exit, pipeline.exit; generated objects and gen.json under gen/; comparison, frame summaries, context, claim and verdict records under loads/. Sequential generation uses CPUs 12-15 and a 6 GiB virtual-memory limit. Guest loads use CPUs 8-11 outside that limit. Estimated pipeline completion: 2026-12-06 04:38 UTC, based on the predecessor's 699/675-second generations; completion is not measured yet.

The pipeline generates only post-fg2gAp and post-vGBOlO, compares each against round 109 with bsame.py, stops on same, retained or busy, and performs an indexed first load only after reserved. It adds accepted/refused verdicts to the shared index. The candidate source commit and start/end content identities are checked before loading. No new B has a verdict at receipt creation. No production change has landed.

Counts before -> after this receipt, retained verdicts with no census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Exact next step: when the pipeline outputs exist, read generation and load exit files, candidate frame summaries, bsame decisions and indexed verdicts. If both named requests gain, land copyhelper111 with wt.sh land. If the frame fits but the processing limit remains, use the retained P0x4466-P0x446f histogram to implement the byte-tail lowering with a static count/invariant proof. If the frame is still above 512, use the candidate's private reconstruction records and new instruction mapping to name the remaining cell before another change. Keep all earlier verdicts attached to their B. Preserve or drop the candidate through wt.sh when work ends; the worktree was created about 04:05 UTC and must be landed or removed before 07:05 UTC.

Blocker to the next dependent step: generation and first-load outputs are pending. The no-waiting rule ends this session while the pipeline runs. Raw evidence and candidate commits remain available; no raw output was deleted.
