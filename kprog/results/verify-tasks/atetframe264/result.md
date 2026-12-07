atetframe264: return-dependency candidate committed; generation running

Candidate 03a45308ce9f638fd74abfca0499d30be3d45641 — Retain saved arm64 return dependencies in local frame storage.
Unlanded production: restored 50d248947f dependencies plus the instruction-free return annotation and dependency-based local spill placement. Native return values and default behavior are preserved. Ten focused tests pass; annotation compiles for BPF.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Retained B at 50d248947f remains refused: 10,010,225 processed; stack 408 B; B47011/P0x2980. Candidate has no verdict yet.

Running: generation PID 1123745, pipeline PID 1123746. Raw: /workspaces/kprog-raw/atetframe264/. Expected generation 04:38Z; load/collection about 04:48Z. Generation-only 6 GiB cap; Spark guest 16 GiB. Pod 10.42.1.20, port 47264. Pipeline compares with bsame, skips same/retained/busy, loads a reserved changed B once, indexes and summarizes it, and lands on acceptance or saves/drops otherwise.

Exact next step: read pipeline-state.json and pipeline.done/pipeline.error; do not repeat completed generation/load. Collect load-results.json, vlog.txt, results/atetframe264-001/, and worktree-land.log/worktree-drop.log into the committed receipt, naming the precise verdict and landed/saved hash. If pending, preserve the existing claim and finish collection of atetframe264-001-result.tar.gz. Worktree /var/tmp/kprog-worktrees/kprog-atetframe264 TTL ends about 07:19Z. No external blocker; session ends at the running-job boundary.
