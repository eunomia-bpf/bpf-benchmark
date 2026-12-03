# Arm64 Tracee copy-contract LLVM diagnosis

This step completed the optimized LLVM inspection for post-BYpc61.
Production changes landed: zero. Newly generated B: zero. New verifier loads:
zero. The two retained objects were inspected without loading them again.

| Application | Scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | post-BYpc61 and post-JKA8lH; retained verdicts | 0/2 | 0/2 |
| Tracee | five-request group; retained verdicts | 1/5 | 1/5 |

post-1Pr8DN retains its accepted verdict. Other applications were untested;
no application census ran. Both retained refusals remain B120363 after
16777217 processed instructions, with stack depth 440.

## Completed inspection

The source base is 3cdc25d8af0cb838afd7d2127b4096521fed777d plus the saved
candidate.patch, which adds bpf_task_pt_regs to the nonalias helper set.
That patch remains unlanded. The retained B generation driver and the current
kprog/verify source commit are c6db3ef927932077af2c9cbe7b9507c483d222f9.
No verification-tool code changed. source-identity.json records input hashes.

contract_ir.py compiled the diagnostic source with clang 18, -O2, no debug
information, RLIMIT_AS=16777216 KiB and one heavy process. Clang returned 0;
child peak RSS was 5349508 KiB. The optimized IR is complete. The launcher's
separate tail error and its cause are recorded in wrapper-status.txt.
The diagnostic inline-assembly marker was used only for LLVM inspection.

At IR line 169324 the six operands of copy_contract_5018 are:
`i64 %96117, i8 %93157, i8 6, i32 1, i32 0, i32 1`.
They are bound, source tag, destination tag, and the compile-time-constant
flags for bound<=4095, source==SCALAR, destination==MAP_VALUE respectively.
P's bound is 0..4094: %93161 is masked with 4095; the zero case exits at
IR 169285..169287; %96117 subtracts one using W arithmetic.
The destination tag is constant MAP_VALUE (6). The source tag is dynamic.
The source-tag predicate is the missing compile-time conjunct. The outlined
arm64_sim_bpf_copy_scalar8 symbol has zero occurrences in this optimized IR.

## Source-tag producer

%93157 merges %93147 with scalar-zero arms. %93147 receives %92894;
%92894 includes a tag loaded through %92882 from the simulator's packed
stack-tag storage, plus ABI (1), MAP_PTR (5), and scalar-zero alternatives.
The producer is the generic memory-read lowering associated with P0x4c84,
`ldr x9,[x9,#8]`, following P0x4c78 and P0x4c80. Its input base tag %92700
and stack-path discriminator %92703 remain PHIs. The excerpt retains those
PHIs and the 280-byte stack-biased tag lookup. A scalar assumption would
discard modeled alternatives. This diagnosis does not establish that those
alternatives are feasible in P or classify the refusal as P-side.

The diagnostic marker is inside the loop-header label; its optimized IR is
inspection evidence, not a newly generated B or a checker verdict.
post-JKA8lH was rendered, but its optimized marker was not compiled in this
step; its exact missing conjunct remains unmeasured.

## Exact continuation

Start from /workspaces/kprog-raw/atrlimit17/post-BYpc61-contract.ll.gz and
post-BYpc61-contract.c.gz; inspection-sha256.tsv identifies both. Their
compressed copies remain on the PVC so this successful compile need not be
repeated. The committed source-tag-context, source-tag-chain, producer and
contract excerpts give the immediate SSA and native-instruction starting points.
Trace %92700/%92703 through P0x4c78..P0x4c84 to determine which provenance
facts can be preserved or which existing dispatch can be simplified faithfully.
Inspect the corresponding source-tag producer in post-JKA8lH. Generate changed
B and load the pair once after a candidate exists; check post-1Pr8DN before
landing a gain. The census supplies full application counts.

The task worktree was dropped after the completed diagnosis. The saved patch
and complete compressed inspection products remain on the PVC. Uncompressed
compiler intermediates were removed. No compiler process or guest remains.
