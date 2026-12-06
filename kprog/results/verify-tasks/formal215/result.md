055549f946 — Align R30 reader proofs with current exported temporary bindings.
af808a71c6 — Align dependent R30 tag readers with current exported bindings.
85fb9b3d77 — Align memset backedge proof with exported step fragment.
Production changes: 0 lines. Proof changes: 5 modules, 45 added/45 removed lines; all 89 existing theorem names retained; added proof placeholders: 0.
Focused R30 word-reader build passes (379 jobs). Both dependent R30 tag-reader modules build successfully.
Focused memset transfer-loop build passes (394 jobs), including the migrated backedge.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: running; wrapper PID 86419; source commit 85fb9b3d778f1a5f93ca83f47aa7ce2012418d2f.
Environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
First direct-dependent failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerReturnProvider.lean:20:2: actual RETURN materialization changed.
Further direct-dependent errors include Arm64CiliumCallerMOVReturnProvider and removed temporary _t'14558.
Exact next step: read /workspaces/kprog-raw/formal215/make-check.exit and the first full-check error; migrate Arm64CiliumCallerReturnProvider and Arm64CiliumCallerMOVReturnProvider actual materialization decomposition and temporary bindings, then build their dependents in dependency order.
Background output: /workspaces/kprog-raw/formal215/make-check.log, make-check.exit, make-check.finished; expected finish within about 5 minutes of make-check.started.
Raw evidence: /workspaces/kprog-raw/formal215/. Receipt: kprog/results/verify-tasks/formal215/.
This proof-only task uses the shared tree as its brief directs; it has no production worktree, bytecode generation, byte comparison, checker load or timing run.
First full-check failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVReturnProvider.lean:21:2: actual RETURN materialization changed
