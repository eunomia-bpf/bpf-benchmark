Proof commits (production lines changed: 0):
2fb89c4929 — Propagate current MOV transition counts to native and zero-register calls
9bec7dde91 — Align UADDLV path frame proofs with current exported temporaries
a01d75bf82 — Align caller half-data read environment proofs with current exports
49c49c5540 — Bind caller table-write proofs to current exported statement and temporaries
Focused builds: 4/4 passed; five migrated modules; all 33 theorem names preserved.
Full make check at 49c49c5540eb8135f503c6d4235c8c4990702914: completed; PID 793045; exit 2. 11 proof diagnostics across five dependent modules; previous run had 21 across five modules.
Environment: CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Raw evidence: /workspaces/kprog-raw/formal197/. Full log: make-check.log; completion: make-check.exit; launcher: make-check.sh.
Exact next step: Migrate Arm64MovKeepZr.lean:80 (157 -> 159), Arm64MovImmediateWide.lean:158 (204 -> 206), and Arm64MovKeepRead.lean:146 (106 -> 108), propagating the counts through their callers. Then migrate Arm64CiliumCallerConfigHalfWrite.lean:23 to the current exported write tail and Arm64CiliumCallerExit.lean:128 to the current table-write transition count. Focused-build and commit each group, then run make check.
Blockers: full make check has dependent proof obligations; first is Arm64MovKeepZr.lean:80:16.
Background jobs: none; make check PID 793045 completed.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
