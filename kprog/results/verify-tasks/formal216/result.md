26c4396440 — Align return-provider proofs with exported pair materialization.
63695f99a1 — Carry pair temporary through return-cache and entry proofs.
bf3c1d0195 — Align return-provider dependent frames and store-tag bindings.
Production changes: 0 lines. Proof changes: 9 modules, 131 added/53 removed lines; all 145 existing theorem names retained; six supporting lemmas added; added proof placeholders: 0.
Focused provider build passes (380 jobs). ReturnMaterialize, MOVReturnCache, ReturnOutcomes, MOVReturnEntry, StoreTag, and MemoryWriterPrefix build successfully.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exited 2 at source commit bf3c1d01952a1fb81d1293a554ae3b97c07a1722; wrapper PID 100861 finished.
Environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
First full-check failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVStoreTag.lean:47:58: Unknown identifier `_t'14556`
The remaining MemoryWriterAddress frame and LinkedReturnSuffix composed-count changes are committed; their build is blocked by the failing guard import.
Exact next step: migrate Arm64CiliumCallerMOVStoreTag temporaries _t'14556/_t'14557 to the current exported bindings (the ordinary StoreTag module now uses _t'14480/_t'14481); then migrate Arm64CiliumCallerMemoryWriterGuard guard/branch/SP decompositions, current fragment references and ABI temporary _t'14553. Build dependents in dependency order, including MemoryWriterAddress and LinkedReturnSuffix, then run make check once after the next group.
Raw evidence: /workspaces/kprog-raw/formal216/. Committed receipt: kprog/results/verify-tasks/formal216/.
Background jobs: none. The predecessor full-check result was read without rerunning it.
Proof-only task: no production worktree, bytecode generation, byte comparison, checker load, timing or paper change.
