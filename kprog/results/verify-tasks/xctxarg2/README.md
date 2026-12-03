# Context-load SSA diagnosis

One optimized-IR diagnosis step completed on 2026-12-03. Generation source: 5739cefd1a999ac39414e20bda520ae816fba857. Verification tool source last commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. This step generated post-9f2nfr for inspection and performed zero verifier loads. Production changes: 0 lines. New acceptance counts were not measured.

| Named application subset | Before accepted | Before refused | After |
| --- | ---: | ---: | --- |
| Cilium | 0 | 5 | not loaded |
| OTel | 0 | 1 | not loaded |
| Tracee | 0 | 14 | not loaded |

These are the 20 named requests, not application census totals. programs.tsv retains their recorded refusals, source log paths and verification commit; vlog-summary.tsv was produced with coordinator/tools/vlog.py on those retained logs. Every six modified-context requests has recorded B1546, processed 2749, stack 120 and refusal `dereference of modified ctx ptr R1 off=40 disallowed`: post-9f2nfr, post-OiT9nK, post-Vbr8q6, post-WzkiRt, post-j33r6k, post-zfqTcT.

## Captured cause for post-9f2nfr

The generated source corresponds to P0x109 (`lea rcx,[rax+0x28]`), P0x10d TEST, P0x110 JNS and P0x112 (`mov rcx,[rcx]`). The sign branch remains in optimized IR as `%9544 = icmp slt i64 %9543, 0`, branching to block 9545 before the load.

The optimized frontend has correlated pointer and tag PHIs:

- `%341 = phi i8 [ 1, %327 ], [ 0, %335 ]` and `%342 = phi ptr [ %0, %327 ], [ %339, %335 ]`.
- `%352 = phi i8 [ %341, %340 ], [ 1, %349 ]` and `%353 = phi ptr [ %342, %340 ], [ %0, %349 ]`.
- `%9541` is tied identity of integer 40; `%9542 = ptrtoint ptr %353 to i64`; `%9543 = add i64 %9541, %9542`; `%9546 = inttoptr i64 %9543 to ptr`.
- `%9557` merges `%9546` with the probe-read result. `%9569` merges `%9557` with null through native memory-access handling. Block 9576, guarded by `%9572 = icmp eq i8 %9568, 1`, performs `%9578 = load volatile i64, ptr %9569`.

`context_origin` follows only exact tied identity calls. `canonical_context_loads` then asks GetPointerBaseWithConstantOffset for a constant pointer displacement and requires the resulting base to be function argument 0. The pointer PHIs, paired type tags and integer address arithmetic above are outside that walk. Folding the tied integer 40 alone does not establish a direct context base for `%9569`. The pass reports one canonicalized context load for the complete captured program; that count does not identify the refusing load.

post-9f2nfr-ssa.txt records exact frontend lines. canonicalizer.txt records the existing matching code. source-identity.json records hashes of the generated artifacts and intermediates. Raw capture, commands and the complete frontend are under `/workspaces/kprog-raw/xctxarg2/capture/`. capture.py records the direct generation call with the service metadata normalization and map sorting. The task worktree was dropped after capture; no production patch was made.

## Next step

Create the next task worktree and start from `kprog/x86/packet_bounds_ir.cpp:context_origin/canonical_context_loads`, post-9f2nfr-ssa.txt, and `/workspaces/kprog-raw/xctxarg2/capture/trusted_x86.bpf.bounds-input.bc`. Resolve context provenance on the existing guarded path through correlated pointer/tag PHIs and the constant ptrtoint/add/inttoptr expression. Prove that the load operand on that path is original ctx+40 before expressing the access with original ctx and displacement 40; retain the sign branch and other paths. Generate changed B from that task worktree, load each of the six requests once, and use the named-program gain/no-loss landing rule. Continue the remaining 14 context/map helper-argument cases from the predecessor result.md afterward.

No P-side defect was established. No external blocker was encountered. This session ends at the operator-requested one-diagnosis boundary; the compiler fix and verifier loads remain the next step.
