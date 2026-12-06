Proof commits:
bb7f7a02a9 — Propagate current reader transition counts through MOV immediate calls
a0d6efcf11 — Propagate current zero-reader transitions through MOV keep suffix
a0ddf2183d — Align high-half reduction proofs with current exported temporaries
3149a427c2 — Align next-ALU caller proofs with current exported temporaries
43ab6a9b0c — Bind caller writer guard proof to current exported statement
8f263e42aa — Align vector-store and caller byte-dispatch proofs with current exports
Production lines changed: 0. Proof modules changed: 10. All 86 existing theorem names preserved.
Focused builds pass for all ten migrated modules. Initial inventory: 24 diagnostics in 10 modules.
Full make check at 8f263e42aa6b45f8e3db6477c8538923b3a260bc: completed with exit 2; 14 diagnostics in 6 modules.
Log: /workspaces/kprog-raw/formal195/make-check-final.log; completion: make-check-final.exit.
CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Raw evidence: /workspaces/kprog-raw/formal195/. check-evidence.tar.gz contains the receipt-time snapshot.
Exact next step: Migrate Arm64MovImmediateView.lean:53:16 and :73:16 to the current 206/177 transition bounds, then address the dependent obligations listed by module in stages.json, preserving every theorem name. Focused-build and commit each group, then rerun make check with the recorded environment.
Blockers: full make check has remaining dependent proof obligations; first is Arm64MovImmediateView.lean:53:16.
Background jobs: none; make check PID 774821 completed.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
