87703010b0 — Align MOV store-tag proofs with exported temporary bindings.
792bc9e907 — Align memory-writer guard and SP proofs with current export.
ca86fd31d3 — Carry exported tag-index assignment through address proofs.
Production changes: 0 lines. Proof changes: 7 modules, 103 added/85 removed lines; all 125 existing theorem names retained; added proof placeholders: 0.
MOVStoreTag focused build passes (387 jobs). Ordinary guard build passes (382 jobs). Both guard/SP paths build successfully (391 jobs). Both address modules and MemoryWriterWord build successfully in the dependent build; LinkedReturnSuffix reaches MemoryWriterMask import obligations.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check exited 2 at source commit ca86fd31d365083b38078a0ee5d558fcbc66a719; wrapper PID 114379 finished.
Environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
First full-check failing obligation: Arm64MemcpySource.lean:136:2, InternalRun.trans enter reader leave has 1+76+1=78 steps; its declared obligation requires 76.
Other full-check failing modules: Arm64CiliumCallerMemoryWriterMask and Arm64CiliumCallerMOVMemoryWriterMask, nine errors each.
Exact next step: reconcile Arm64MemcpySource.lean:136:2 with the current 78-step composed run and its callers; then migrate both MemoryWriterMask source/body/branch decompositions (ordinary first errors at lines 64:50 and 54:8) and composed step counts (ordinary line 296:16) to the current exported address body. Address now executes 21 steps and sets ___a64_stw_tag_index; temp_frame additionally requires its inequality. Continue the suffix/import chain, focused-build each group, then make check once.
Raw evidence: /workspaces/kprog-raw/formal217/. Committed receipt: kprog/results/verify-tasks/formal217/.
Background jobs: none. This session's full-check failure and inventory complete the requested bounded step.
Proof-only task: no production worktree, bytecode generation, byte comparison, checker load, timing or paper change.
