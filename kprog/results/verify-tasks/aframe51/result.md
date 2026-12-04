# Exact next step

The exact next step is to start a task worktree, apply the saved aframe50 candidate chain through 852b879841, and reduce caller auxiliary state carried across the numeric bulk-fill iterator at kprog/verifier_range_shaping.h:406-410. The current B at 852b879841 refuses at B14922, the final 64-bit store of a 64-byte fill group, with auxiliary stack depth 488 B and 16,777,217 processed instructions. Start with kprog/verifier_range_shaping.h, kprog/arm64/micro-prog/generate_micro_sim_proofs.py auxiliary read/lifetime selection near line 865, and kprog/verifier_shaping.py bounded-fill native facts and emission. Revisit the lifetime of native values around that iteration while preserving every native store and exit; the three representation changes alone yielded zero accepted requests.

The previous B at 251fe3f4bd refuses at B49725, generated source line 58898, native P0x2910 (and w13, w8, #0xfff). B at b9211480b4 refuses at B58278, generated source line 89795, native P0x3ba0 (str w24, [sp, #236]). The source instruction and label maps in evidence.tar.gz preserve those locations. No native-program semantic refusal has been established.

The continuation remains scoped to Tracee post-TNNfTY. Requests accepted earlier retain their verdicts without regeneration or reload. Compare any newly generated B with its most recent retained B using bsame.py and obtain a vindex claim before its single load.

Saved candidate chain: /workspaces/kprog-raw/worktrees-saved/kprog-aframe50-20261204T191640Z

The aframe50 task worktree was dropped after zero acceptance gain. Its six candidate commits are saved as patches there, and candidate.patch retains the complete source delta from ae6eaf7908 through 852b879841. The three new candidate commits in this continuation are 251fe3f4bd, b9211480b4 and 852b879841. No production change was landed.

Generation statuses are zero for gen-dynamic, gen-tail and gen-tail-iterator. All three new B loads completed once and have durable vindex records. No generation or load PID remains. The aframe50 Spark1 driver ended with status zero after batch-006, its verification container is absent, and PID 1427927 has exited.
