# Exact next step

Collect the one logging-only capture already running for post-xKDiTz B generated at 79d96ac6c2bd00a9781461aa696f4e05e9d7219e. Do not start another capture or verdict load for that B. Read /workspaces/kprog-raw/agenerr48/analysis.done, postprocess.log, histogram.json and agenerr48diag-diagnostic-result.tar.gz.

Spark1 capture PID 1738026, directory /home/yunwei37/kprog-verify/agenerr48diag/, log capture.log, child guest PID in guest.pid. Workspace diagnostic server PID 167140 on port 35563; postprocessor PID 167141. Estimated finish 2026-12-05T20:06Z, an estimate. The postprocessor analyzes the returned compressed state buffer and stops its server. The capture compresses the full buffer and removes the redundant uncompressed copy before upload.

The generation and ordinary first load are complete: generate.done=0, collect.done=complete. Candidate 79d96ac6c2bd00a9781461aa696f4e05e9d7219e has a 496 B single frame and an indexed processing-limit refusal at B5186, processed 16,777,217. records.json names the exact B, contexts, source/tool commit and retained log. Its preceding b656e10ffc B remains refused for combined frame 560 B. post-BYpc61 and post-JKA8lH retain acceptance and are excluded from generation/loading.

The worktree was saved and dropped with wt.sh drop agenerr45. Saved chain: /workspaces/kprog-raw/worktrees-saved/kprog-agenerr45-20261205T200023Z; candidate commit 79d96ac6c2bd00a9781461aa696f4e05e9d7219e and its parents remain available. No production candidate is on master. Create a fresh authorized task worktree and restore that saved chain only after reading the diagnostic.

Use the histogram's measured instruction and register states to choose the next semantics-preserving lowering change. Start from instruction-evidence.json, candidate-frame-layout.json, the diagnostic histogram, kprog/arm64/arm64_sim_local_bpf.h, kprog/formal/c/VerifierLoopShaping.h and kprog/verifier_shaping.py. Generate only the still-refused post-xKDiTz, compare to its latest retained B and load a different unrecorded B once through vindex. Land only when it gains. No performance or paper work is part of this continuation.
