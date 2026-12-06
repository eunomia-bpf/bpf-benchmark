a800a3dd02a94cf6ccf1a365c2cdb833f9d65b01 — Align XDP pointer path with exported selector binding
c08b38b3fdcf0a1b8772acdf50ca3ebb18f3e23e — Align XDP field guards with exported statement bindings
Production changes: 0 lines. Proof changes: 2 modules, 4 added/4 removed lines; all 30 existing theorem names preserved; added proof placeholders: 0.
Focused builds: XDPPointer, XDPField, NativeContextPair passed. Route dependency build recorded MOVSTPPrefix.lean:25:98.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2; source commit 429522be347f806232bb506be17ce98cc248645f.
First recorded obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerXDPReaderTag.lean:327:26: Tactic `assumption` failed.
Exact next step: Migrate KProgFormal/ClightRefinement/Arm64CiliumCallerXDPReaderTag.lean:327:26 (Tactic `assumption` failed), focused-build and commit its proof group, then continue dependency order; MOVSTPPrefix.lean:25:98 is also recorded. Run the next full check after the group.
Background jobs: none.
Blocker: error: KProgFormal/ClightRefinement/Arm64CiliumCallerXDPReaderTag.lean:327:26: Tactic `assumption` failed.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal225/. Receipt: kprog/results/verify-tasks/formal225/.
The assigned step covers proofs and records; no bytecode generation or load applies.
