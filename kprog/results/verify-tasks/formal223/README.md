1713e6b081 — Align linked table-write proofs with exported temporary identifiers
59329d12cf — Account for caller transitions in terminal-reader proof composition
Production code changes: 0 lines. Proof changes: 5 modules, 24 added/23 removed lines; all 21 existing theorem names retained; added proof placeholders: 0.
Focused builds: linked table writes=0; terminal completion and native return first=1, after count composition=0.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2; source commit 59329d12cf89af3282acf60d8b2910638c07f9f9.
First recorded obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerLinkedLinkExit.lean:102:4: Type mismatch
Exact next step: Read /workspaces/kprog-raw/formal223/make-check.exit and make-check.log without rerunning; migrate Arm64CiliumCallerLinkedLinkExit.lean:102:4 by aligning finalTemps at lines 45-46 with the current table-write temporary identifiers (_t'13472 and _t'13471), then migrate later recorded obligations in dependency order. Focused-build and commit each group; run the next full make check with the recorded environment.
Background jobs: none.
Blocker: full proof check records a linked exit environment composition mismatch.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal223/. Receipt: kprog/results/verify-tasks/formal223/.
The assigned step covers proofs and records; no program generation, comparison or loads.
