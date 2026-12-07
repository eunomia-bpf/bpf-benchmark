Tracee post-LSEu4v scalar copy-result merge

Production candidate: 939827e048 Preserve a scalar copy result across private handled-state joins (unlanded). Continues b936e3aadf on current master. The new delta initializes the packed result to zero and materializes it before the handled test; the retained candidate lowering and its source tests are included.

Measured cause: the caller never defined __x86_copy_result on the unhandled edge. The retained load stored handled=0 at B486174, skipped the copy at B486175, then reloaded private handled storage at B486609. The checker permitted handled=1 at B486611 and decoded R8's destination pointer at B486613. The helper's own return expressions are numeric on every path. The correction defines a scalar on the unhandled edge and keeps that definition live through the merge without changing the native byte-copy sequence or fallback behavior.

Validation: 15 focused source tests passed. The new candidate has no checker verdict yet. The prior B at b936e3aadf retains its refusal: 1,057,677 processed, first refusal B486613, rounded chain 512 bytes.
Counts: named Tracee cohort before 0/1 accepted, after on landed source 0/1; new verdict pending. Recorded x86 census baseline remains 299/385. No new whole-application count is established.

Background PID: 1117316; child generation PID file /workspaces/kprog-raw/xlsframe122/generate.pid. Source worktree: /var/tmp/kprog-worktrees/kprog-xlsframe122. Started 2026-12-07T04:25:03.863249+00:00; expected generation/pipeline completion around 2026-12-07T04:45Z based on predecessor generation of 1,056 seconds. The worktree remains within its 3-hour TTL.
Outputs: /workspaces/kprog-raw/xlsframe122/pipeline-status.json, generate.log, gen/, frames.log, bsame.log, claim.log, verdicts/, summary.log, land.log or drop.log, finish.exit.
The background driver performs generation with the 6 GiB limit applied only to generation, frame analysis, bsame comparison, durable claim, one changed-B load outside that limit, indexed verdict recording, and conditional landing. It drops and saves an unaccepted candidate, removes completed compiler intermediates, and commits its final receipt.

Exact next step: read finish.exit and pipeline-status.json when output is ready. On acceptance read land.log and receipt-final.log, and continue the census from the landed commit. On refusal read summary.log and verdicts/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v.json and map its first refusal; do not reload that indexed B. If generation or loading stopped before a verdict, resume only that unfinished step using the recorded candidate and claim state. If generation remains active, leave this job to finish.
Blocker: generation and the new candidate's first verdict are pending. No landing is claimed.
