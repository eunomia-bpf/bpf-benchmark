Proof commits:
ebf1b9a0bb — Align MOV dispatch environments with current exported temporary identifiers
77d6316319 — Align CNT reduction call-site proof with exported temporary identifiers
40646a6b86 — Bind caller ALU proofs to the current exported statement
5f393c0b06 — Align caller reader and writer proofs with current exported temporaries
37e892b34b — Align CNT entry-reader pointer temporaries with current exports
9c944c83a0 — Propagate register-reader transition counts through MOV suffix proofs
Production lines changed: 0. Proof modules changed: 7. All 67 existing theorem names preserved.
Focused builds pass for all seven migrated modules.
Predecessor dependents exit 1 and make check exit 2; initial formal194 make check exit 2 exposed dependent obligations.
Full make check at 9c944c83a0dd9c0952c10c6a1592d0eb3aef4495: completed with exit 2.
Log: /workspaces/kprog-raw/formal194/make-check-final.log; completion: make-check-final.exit.
Full check completion is recorded in make-check-final.exit.
CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Raw evidence: /workspaces/kprog-raw/formal194/. check-evidence.tar.gz contains the receipt-time snapshot.
Exact next step: Migrate error: KProgFormal/ClightRefinement/Arm64MovImmediateCall.lean:114:33: Application type mismatch: The argument. Preserve every theorem name, focused-build the group, then rerun make check with the recorded environment.
Blockers: full make check has remaining dependent proof obligations; see stages.json for diagnostics.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
