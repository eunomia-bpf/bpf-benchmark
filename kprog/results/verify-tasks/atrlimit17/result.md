# atrlimit17 result

Completed one LLVM diagnosis. Production commits: none. New B objects and
verifier loads: zero. Tracee pair 0/2 -> 0/2 retained; five-request group
1/5 -> 1/5 retained; post-1Pr8DN retains acceptance. Other apps untested.

post-BYpc61 marker operands:
(i64 %96117, i8 %93157, i8 6, i32 1, i32 0, i32 1).
The missing compile-time conjunct is source==SCALAR. Bound is P-derived
0..4094; destination is constant MAP_VALUE. The source tag comes through
%93157 <- %93147 <- %92894, including a packed stack-tag load %92882.
Its generic load producer is P0x4c84 (ldr x9,[x9,#8]); input base tag
%92700 and stack discriminator %92703 remain PHIs.
No P-side refusal classification or scalar assumption is justified yet.
post-JKA8lH's optimized marker remains uncompiled.

clang returned 0, maxrss 5349508 KiB under RLIMIT_AS=16 GiB.
The shell launcher returned 127 after compilation because editing its
running script shifted bash's input offset; wrapper-status.txt preserves
this separate error. The complete optimized IR and child rc=0 are retained.

Exact next step: read post-BYpc61-source-tag-context.txt and
post-BYpc61-source-tag-chain.txt, then trace %92700/%92703 and the P0x4c78
producer in the full compressed LLVM/C sources. Both are on the PVC at
/workspaces/kprog-raw/atrlimit17/post-BYpc61-contract.{ll,c}.gz.
Do not recompile this completed diagnostic. Inspect JKA8lH's corresponding
producer, then preserve provenance in a faithful candidate, generate/load
new B for the pair once, and check post-1Pr8DN before landing.

Source base: 3cdc25d8af0cb838afd7d2127b4096521fed777d plus candidate.patch.
Verification driver: c6db3ef927932077af2c9cbe7b9507c483d222f9, unchanged.
The worktree is dropped; saved patch and compressed inspection inputs/IR
remain on the PVC. No task compiler or guest remains.
Receipt: kprog/results/verify-tasks/atrlimit17/README.md.
