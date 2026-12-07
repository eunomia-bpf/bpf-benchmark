# Saved arm64 return dependency placement

Named request: `arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ` (Tetragon).
Candidate `03a45308ce9f638fd74abfca0499d30be3d45641` restores the saved `50d248947f` dependency lowering on current master and adds an instruction-free tied return-operand annotation. Physical spill provenance follows that operand's reaching dependencies and retains their frame storage before scalar map placement. Native values and the existing return default arm remain unchanged. This follows kprog/docs/design.md specialization step 2.

Ten focused tests pass: three return-dependency cases, three private-lifetime cases and four tag-storage cases. The annotation compiles with clang-18 for BPF; its assembly contains only the register move and exit. Tests and annotation artifacts are recorded under `/workspaces/kprog-raw/atetframe264/`.

The retained B at `50d248947f` remains refused: 10,010,225 processed, stack 408 B, first refusal B47011/P0x2980. The measured evidence is retained in `kprog/results/verify-tasks/atetframe262/instruction-evidence.json`: X30 values 0x948, 0xaac and 0xb2c are saved at P0x28e8 and restored at P0x2978; the map-backed representative loses its interval. The candidate has no verdict yet.

Named counts before → after: Tetragon 0/1 → 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 → 0/0. Candidate gains await its first verdict.

Generation PID 1123745 and pipeline PID 1123746 started at approximately 04:33 UTC. Expected generation finish approximately 04:38 UTC; comparison and first 16 GiB Spark load/collection approximately 04:48 UTC. The host generation alone has the 6 GiB limit. The current pod address is 10.42.1.20, transfer port 47264. The scripts were syntax-checked before launch.

The pipeline compares against the retained atetframe257 B using bsame.py; same/retained/busy stop without a load. A reserved changed B gets one Spark stock-checker load, its indexed verdict and vlog.py summary. The pipeline lands the worktree on acceptance and saves/drops it otherwise. No performance jobs run.

Next step: read `/workspaces/kprog-raw/atetframe264/pipeline-state.json`, `pipeline.done` or `pipeline.error`, without repeating completed generation or loads. If complete, read `load-results.json`, `vlog.txt` and `worktree-land.log` or `worktree-drop.log`, then commit the collected receipt with its exact verdict and landed/saved hash. If pending, continue the existing claim and transfer; archive expected at `atetframe264-001-result.tar.gz`, load outputs at `results/atetframe264-001/`. The task worktree was created near 04:19 UTC; its 3-hour TTL ends near 07:19 UTC. No external blocker is recorded.
