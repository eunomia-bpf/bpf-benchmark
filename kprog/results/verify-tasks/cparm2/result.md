# Exact next step

Read /workspaces/kprog-raw/cparm2/analysis.done and analysis-summary.json when present, followed by histogram.json and source-map.json. The background analysis is already scheduled; do not start another diagnostic capture or standard-verdict load of the retained B.

Capture: Spark1 PID 1681035, guest launcher PID 1681042; logs /home/yunwei37/kprog-verify/cparm2/run.log and guest.log. Workspace process IDs and all input hashes are in capture-manifest.json. Expected finish is approximately 2026-12-05 15:45 UTC. If analysis.done is absent, inspect those logs and postprocess.log; if capture/upload finished and analysis failed, run the saved analyze.py then map_b.py only.

Record the measured hottest instructions, differing register/stack-slot values and exact P mapping in the continuation receipt. Then reduce that measured state-growth cause while preserving P semantics and the 448-byte rounded chain. Start a fresh task worktree at current master and restore candidate.patch, or the saved cparm2 worktree patch at /workspaces/kprog-raw/worktrees-saved/kprog-cparm2-20261205T153424Z. Production file for packed metadata: kprog/verifier_range_shaping.h; helper/cursor lowering: kprog/arm64/trusted_specializer.py and kprog/arm64/arm64_sim_local_bpf.h.

The retained B is /workspaces/kprog-raw/cparm1/packed-gen/arm64_qemu_corpus_19700101_000002_713901-post-rLjXt6/trusted_arm64.bpf.o. Its context is /workspaces/kprog-raw/cparm1/contexts/arm64_qemu_corpus_19700101_000002_713901-post-rLjXt6.json. The original generated C is /var/tmp/kprog-tmp/cparm1/packed-gen/arm64_qemu_corpus_19700101_000002_713901-post-rLjXt6/generated/trusted_arm64.bpf.c. Prior instruction, frame and source evidence remains under /workspaces/kprog-raw/cparm2/prior-*.

For a genuinely changed candidate B: compare with bsame.py, use vindex lookup/claim/add, and load once under the current claim protocol. Apply the 6 GB limit only to generation. Land when the named request gains; otherwise retain its verdict with its B. There is no pending standard-load claim from cparm2.
