# Continuation

Tracee post-DtnFwf: 0/1 -> 0/1. Same B at 7a30fd4032 retained its prior refusal without a load; each distinct B in this continuation received one first load.

Exact next step: reduce carried static state before P0x2860 (ldr x25, [x13]) while preserving native semantics; begin at B28339 / closest native block P0x2860 (generated source line 28526). Start from candidate.patch, batch-006-instructions.txt, batch-006-source.txt, batch-006-state.txt, batch-006-native.txt, observations.json and context.json. The full-copy exit must retain count == native bound; the zero-byte exit must retain its consumed prefix and native test flags. Compare the next B with /workspaces/kprog-raw/arange25/gen7/arm64_qemu_corpus_19700101_000002_713901-post-DtnFwf/trusted_arm64.bpf.o using bsame.py, then use the verdict index before any first load. Continue the other still-refused range groups after this request.

Blocker: processing limit 16,777,216; no genuine semantic refusal in P was established. All generation and loads finished. No background generation/load PID or pending reservation remains.

Raw output: /workspaces/kprog-raw/arange25/. Candidate production commits are saved by wt.sh drop arange25 when no named request gains.

Resource blocker: df recorded 94 GB available on the shared container disk, below the 120 GB floor. Completed compiler product directories build2 through build6 were removed. Restore the floor before further generation; preserve unrelated writers and their products.

Saved task: /workspaces/kprog-raw/worktrees-saved/kprog-arange25-20261204T185102Z. Worktree removed. The task Spark guest completed normal shutdown with driver.rc=0.
