Proof commits (production lines changed: 0):
e1b696b016 — Propagate current MOV transition counts through register views
e8f1a54f88 — Align CNT path frame proofs with current exported temporaries
cba07db95a — Align caller pointer evaluation proofs with current exports
b4e9968d04 — Bind caller sequence proof to the current exported statement
987a114f5c — Align vector accumulation proofs with current exported temporaries
6e388868b0 — Locate caller table initializers in the current exported source parts
Focused builds: 6/6 passed; all 47 theorem names preserved in six migrated modules.
Full make check at 6e388868b09135bfe38ba3e7321a35328472fadb: completed; PID 783792; exit 2. 21 diagnostics in 5 dependent modules.
Environment: CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Raw evidence: /workspaces/kprog-raw/formal196/. Full log: make-check.log; completion: make-check.exit; launcher: make-check.sh.
Exact next step: Migrate Arm64MovImmediateNative.lean:118:16 to the current MOV call transition count, then Arm64MovKeepCall.lean:71:16 and the dependent modules in stages.json order. Focused-build and commit each group; rerun make check with the recorded environment.
Blockers: full make check has dependent proof obligations; first is Arm64MovImmediateNative.lean:118:16.
Background jobs: none; make check PID 783792 completed.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
