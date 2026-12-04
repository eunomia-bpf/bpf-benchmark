# X86 census refresh checkpoint

Pinned source: 088a5fa7fd280fcc50f8f5aee4372c2ef6f48bad. Retained landed acceptance: 280/385. Refresh population: 105. Snapshot acceptance: 280/385.
Completed refresh decisions: 9; pending generation or decision: 96. First-load reservations: 6; durable verdict additions: 6.

Per-application accepted/total before -> snapshot:
- bcc: 25/25 -> 25/25.
- cilium: 59/64 -> 59/64.
- katran: 1/1 -> 1/1.
- otel: 12/14 -> 12/14.
- tetragon: 65/116 -> 65/116.
- tracee: 118/165 -> 118/165.

Production changes: zero. Verification-tool revision: 508fd438b146880fc4b7de0b44b8087745cb7257.
Raw data, B, contexts, generation records and checker logs: /workspaces/kprog-raw/xcensus19.

Selection: 277 retained requests were initially extracted and 108 requests queued. Request-column aliases and indexed master records supplied eight further acceptances; five candidate-only xctxtr4 requests were excluded from landed counts and added to generation. The final retained baseline is 280 and the final refresh set is 105. selection-history.json and candidate-only-exclusions.json record this correction. The initial generation manifest is retained separately; eight queued requests are outside the final refresh set and contribute no new load.

Next step: run bash /workspaces/kprog-raw/xcensus19/closeout.sh after the active controller finishes. It regenerates this report, requires all 105 final decisions, drops the task worktree, publishes this receipt and commits through csub/commit.sh. Begin with background.json, progress.json, /workspaces/kprog-raw/xcensus19/controller.log and /workspaces/kprog-raw/xcensus19/generate.log. Reuse the running processes and existing index claims; start no replacement generation or load.
The active generation wrapper, worker, supplemental generation controller and verdict controller PIDs are in background.json. Expected finish is not yet established from the active compiler stages; the original task allocation ends about 09:49Z and worktree TTL ends 10:49:21Z.

Blocker at checkpoint: generation has not completed.
