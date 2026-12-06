Proof commits (production lines changed: 0):
82f3135a02 — Align MOV zero-register, wide-immediate and read proofs with exported transitions.
d2ae86408e — Bind caller half-write proofs to the current exported tail.
0396573e24 — Align caller exit temporaries with current table-write results.
2e189cfea5 — Propagate MOVK read transition counts through ordinary and linked callers.
Focused builds: 4/4 passed; 12 proof modules; all 80 theorem names preserved.
Full make check at 2e189cfea556a1a7f772f0df834cf3c41ed50c4f: completed, exit 2; PID 803830; 21 proof diagnostics observed at receipt time.
First failing obligation: Arm64MovImmediateZr.lean:81:16, InternalRun 175 expected versus 177 proved.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Environment: CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Raw evidence: /workspaces/kprog-raw/formal198/; check-evidence.tar.gz contains a snapshot of the check log and the completed focused builds.
Exact next step: Read make-check.exit and the final make-check.log, then migrate Arm64MovImmediateZr.lean:81 from 175 to 177 and propagate its caller counts. Continue with Arm64MovImmediateOrdinaryCall.lean:56, Arm64CiliumCallerConfigHalfResultTag.lean:61 and Arm64AddOperandReads.lean:95 as reported by that completed check.
Blocker: make check has dependent proof obligations; the first file and line are recorded above.
Background jobs: make check PID 803830 completed.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
