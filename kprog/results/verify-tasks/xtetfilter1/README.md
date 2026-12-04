# Tetragon counted-loop pointer reload

The eight named x86 requests retain eight refusals: Tetragon accepted 0/8 before and 0/8 after this step. Each baseline object generated at 548841a692110bd2630cb55c2976112c2fdcb984 matches the indexed B with digest 9ac02728394d34431ee4369983cac0e442b12bc708dd3382dd23ae39d8bff6b0. The indexed load was generated at 097e76006ed21e10c3b76f78ca92cbb52e37eb9d. The baseline generation and comparison preceded this continuation; this continuation completed all eight indexed-B comparisons. Zero additional program loads ran.

## Instruction evidence

All eight native objects have the same native hash. In the proof-object address space, P0x16b1..16b7 caps RCX at 3; P0x16d3..16d5 forms the four-byte induction limit as 4*RCX+4; P0x16dd initializes RBX to zero, and P0x16fc saves the limit in R13. P0x16bc..16c0 saves process_call_heap+24352 into stack offset 216. P0x1d30 writes four bytes at stack offset 64+RBX, P0x1d34 adds four, and P0x1d38..1d3b exits on equality. P0x1d1c restores RCX from R13 before that comparison.

The retained checker trace at B28772 continues first with R6=4 and R1 in 5..12 (var_off 0xc), then R6=8 with that interval, then R6=12 and R1=8. Its later abstract iterations reach R6=152. The range invalidation for P0x1d30 clears stack cell 27 at B33357 and its saved pointer at B33358. This is the pointer representative saved for stack offset 216. The later P0x1d83 reload becomes B31505, a scalar read from the simulated byte arena. B31530 copies that scalar to R2, and B31541 calls the execve_map lookup. The recorded refusal is R2 type=scalar, after 10954940 processed instructions, with 496 bytes of B stack.

The recorded pointer loss follows an abstract induction path beyond the native equality limit. This evidence identifies a lost loop relation; it does not establish a concrete source-program memory violation. The earlier source-range history remains in the pside receipt.

## Candidate

Unlanded production commit bf940364cf, Preserve counted-loop equality intervals with ordered comparisons, adds 28 lines to kprog/verifier_shaping.py. At adjacent add/cmp/equality branches, two unsigned ordered comparisons encode the same equality predicate. Architectural values, flags, memory accesses, and branch destinations retain their native definitions. The stock checker stays unchanged. The design sentence followed is the faithful interpreter representation of P that the stock checker analyzes as B.

The compiled equality instruction sequence passed 1169 boundary and randomized unsigned-64 input pairs against equality. Python syntax and diff whitespace checks passed. The candidate has no generated application B or application verdict yet.

## Resource boundary and next step

Container available space was 100605337600 bytes, below COMMON.md's 120 GiB floor. Generation was held at that boundary. The task worktree was dropped after its commit was saved to /workspaces/kprog-raw/worktrees-saved/kprog-xtetfilter1-20261204T185106Z/. Its patch preserves the candidate for a new task worktree. No generation or load job remains running.

After container space recovery, create the next task worktree at current master, apply the saved production patch, and commit it there. Generate the eight rows of /workspaces/kprog-raw/xtetfilter1/requests.tsv with that worktree's kprog/verify/gen.py into a fresh output directory; compare every object against the retained object in audit-verdicts.json with bsame.py. For each different B, construct the context with the existing request_context helper, claim it with vindex.py, load only on claim exit 1, and add the first verdict. The predecessor's load-baseline.py shows the request-context and guest setup. Land only when the named requests gain; retain each verdict with its generating source. Begin with the saved patch, render-audit.py, checker-tail.txt, loop-branches.txt, and loop-bound-stores.txt under /workspaces/kprog-raw/xtetfilter1/.

Raw indexed log: /workspaces/kprog-raw/xcensus22/verdicts-20261204T180059Z/x86_kvm_corpus_20261201_164031_677736-post-WjFOXp.log.gz.
