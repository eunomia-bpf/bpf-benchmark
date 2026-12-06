Proof-only migration of the byte data route and tag loop.
ad38b1ab3f Retain applicable byte fault helper theorems during proof migration
79ed144674 Account for byte fault theorem migration and restored statements
cebd0922c6 Align the byte data route equality with its extracted tag body
263523efab Migrate the byte data tag-loop proof to the current export
bfd23a7d41 Preserve byte tag theorem names across the focused module split
Proof changes: 240 additions / 96 deletions across the four proof commits. Production changes: 0. Generated B: 0; bytecode comparisons: 0; checker loads: 0; timing runs: 0; new admissions: 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4722 -> 569/4743; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
The prior net theorem decrease was 26 removed names minus 11 additions = 15. theorem-accounting.json names all 26: 21 applicable statements restored; five former source/answer statements are accounted for by current pointer and fault-exit proofs. The Cilium count is 4737 before formal162, 4722 at this session start, and 4743 now.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Focused restore, ByteDataRoute and current tag-loop builds pass (restore2, route, tagloop2 exit 0). The current tag-loop theorem checks 21 source steps.
Closure at bfd23a7d414c2101541dcb1a6d3d8fa24ba60766 exits 1. First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteDataTag.lean:26:96: Application type mismatch: The argument
Full lake build and make check were not started after closure failed.
No background jobs remain. Ordered confirmation PID 249134 exited with status 1.
Next step: Migrate Arm64CiliumCallerConfigByteDataTag.source at line 26 from the former Sloop over statements 637/638 to the conditional sequence now extracted as choose. Split the selector from its following byte-data route, derive the XDP variable binding and byte read required by the current selector, and thread those facts through source_run and execute. Keep the current tag_run theorem from Arm64CiliumCallerConfigByteDataTagLoop. Then continue the (cell, word, target) state boundary through later callers and derive the GOT symbol weak pointer validity on stores.after. Build the focused dependency, commit it, and run closure, full lake build and make check in order under CPUs 16-19 with LEAN_NUM_THREADS=2.
Receipt: kprog/formal/results/m5-m6-formal163-20261206. Shared-tree proof-only task; no task worktree created.
