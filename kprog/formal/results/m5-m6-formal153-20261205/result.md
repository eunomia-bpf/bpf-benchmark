Proof-only migration follows the current caller export.
a0f2d3e6e1f1e5b592355ca443d0f688a33c9b0e Align STP writer prefix proof with ABI-kind local read
Proof changes: 84 additions / 74 deletions; runtime changes: 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4732 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
WriterPrefix20 now extracts the actual ABI-kind read and conditional following the destination-tag loop. Execution uses the local binding and Mint8unsigned observation, preserves the whole heap, and reaches the next conditional in 24 steps. Result values and temporary frames follow the current assignments.
Focused build: prefix3 exit 0 (938 jobs). Earlier prefix attempts and their exact errors are retained.
Ordered confirmation: closure153 exit 1; full153 not started; check153 not started.
First failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPWriterGuard20.lean:18:2: actual original memory writer guard changed.
Next step: Migrate WriterGuard20 extraction from the current WriterPrefix20.after conditional (flag _t'548) and its actual branch; update its execution, result and frame proofs and from_prefix composition for the 24-step prefix with ABI binding/read. Focused-build and commit it, then restart closure, full lake build and make check in order.
Confirmation PID 109543 has exited; no background jobs remain. No worktree was created for this proof-only task.
Receipt: kprog/formal/results/m5-m6-formal153-20261205.
