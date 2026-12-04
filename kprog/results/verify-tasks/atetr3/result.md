# atetr3 continuation result

Completed: published the predecessor records, recorded each named request's candidate-group first refusal with explicit evidence scope, saved three candidate commits, and removed the atetr3 worktree.

Counts: Tetragon named cohort 0/16 accepted before and 0/16 accepted after; 16 refused in each snapshot. Six candidate loads across three revisions cover two representative requests. The other 14 retain their baseline verdicts and have identical-input candidate-group evidence.

Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetr3-20261204T173603Z
Commits, oldest first:
df3d607bb353af728d38f3ff77f31fb557b50494 Preserve arm64 W-register scalar identity through narrowing
bf5b5a6717dff12f09ac58ce88b8b5a8a6fc9351 Scope arm64 narrow scalar moves to guarded native loads
1a25643059cb26679a5614bf0eaf391b68f3c4b3 Limit arm64 width preservation to its native operation

Next step: the arm64 frame task should start from the three saved patches (latest cumulative candidate 1a25643059), kprog/verifier_shaping.py, /workspaces/kprog-raw/atetr3/frame-comparison.json, and /workspaces/kprog-raw/atetr3/local/records.json. Preserve the source byte accesses and reduce the generated frame sufficiently for the standard 512-byte limit. The latest first refusals are B143313 / R10 -616 for post-BZEDvA and B141528 / R10 -608 for post-JJoagQ; both objects reach -680 in static offsets. The request list is /workspaces/kprog-raw/atetr3/remaining.tsv.

Blocker to candidate landing: named requests remain refused on stack-frame accesses.
Background generation/load jobs for this task: none; finish.done and generate.rc/guest.rc are complete. No expected finish time is pending.
