Cause and instruction evidence are recorded; a production fix remains.

Exact next step: preserve the dominating cbz w2 nonzero fallthrough fact through sub w13, w2, #1, then represent the inner variable-bound copy with numeric iteration inside the existing outer path iteration. Preserve the equality exit before the first read, the first-zero exit after the store, x14/x15/w16 and NZCV on both exits, memory tags and access order. Derive the 4094 bound from P; retain ordinary instruction lowering when the static proof does not apply.

Start at kprog/verifier_shaping.py:2192 (append_bounded_copy, variable-W-bound case near 2368), kprog/verifier_shaping.py:3912 (arm64_counted_region_plan, outer ordering near 4036), kprog/arm64/micro-prog/arm64_abi.py (State.maxima and branch/subtraction transfer), and kprog/arm64/micro-prog/generate_micro_sim_proofs.py:820 (plan emission). Inspect instruction-evidence.json and /workspaces/kprog-raw/ajump1/layout.py first.

Continue only post-djjiwy and post-zxoS6w. The latest retained objects for bsame.py are /workspaces/kprog-raw/aplimit2/fill/gen/arm64_qemu_corpus_19700101_000002_713901-post-{djjiwy,zxoS6w}/trusted_arm64.bpf.o. After an implementation, regenerate from its task worktree, compare these objects, claim each changed B/context and load it once; land only a gaining change.

Blocker: the semantics-preserving nested copy transformation has not been implemented. No background jobs, pending claims or expected output remain from ajump1. Raw evidence and analysis script: /workspaces/kprog-raw/ajump1/.
