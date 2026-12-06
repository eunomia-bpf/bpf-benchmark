Proof commits (production lines changed: 0):
d0bef924ce — Align comparison dispatch temporaries with the current Clight export.
e073c4fcd1 — Propagate current ADD and MUL prefix counts into body proofs.
3338ed6c18 — Resume helper setup at the current caller entry-scalar successor.
e0a8bd7c13 — Propagate ADD and MUL transition counts through caller proofs (16 modules, 18 lines replaced).
Recovered the predecessor's completed comparison, body and helper groups; their focused builds passed.
The resumed caller build passed all eight pairs (16 modules), exit 0. All 118 theorem names in the assigned 21 modules are preserved relative to 335e3bf6f0; the sixteen callers retain all 63 theorem names.
Call counts: ADD-register 471 -> 477; ADD-immediate 334 -> 338; MUL 440 -> 446. Program-entry wrappers: 475 -> 481, 338 -> 342, 444 -> 450.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. All six retained witness source hashes match.
Removed two zero-byte Lean object files left by the disk-full interruption (Arm64MulCall.olean and Arm64MulNativeCall.olean); cleanup is recorded in build-cleanup.log. Raw logs are retained.
Full make check is running at e0a8bd7c1315d6c42aa06ef7260a8104a82edf74, wrapper PID 58452; started 2026-12-06T10:27:07Z.
Environment: CPUs 16-19, LEAN_NUM_THREADS=2, RUSTUP_HOME=/usr/local/rustup, CARGO_HOME=/usr/local/cargo, cargo bin first on PATH.
Expected finish: approximately 5–20 minutes after start. Output: /workspaces/kprog-raw/formal203/make-check.log; completion: make-check.exit and make-check.finished in that directory.
First failing full-check obligation: Arm64CompareOperands.lean:139:2. The composed LHS-reader path takes 3 + 76 + 4 = 83 transitions; the theorem states 81. Further observed locations: Arm64CiliumCallerMOVHelperSetup.lean:57; Arm64CiliumCallerHelperEntry.lean:151; Arm64CnegReadEntry.lean:200,206; Arm64SelectCondition.lean:84.
Exact next step: preserve the running check and record its exit when available; do not repeat it. Migrate Arm64CompareOperands.lean:139:2 from 81 to the proved 83 transitions and propagate that count through its comparison users, preserving theorem names. Then address the recorded caller/condition obligations. All assigned proof changes are committed.
Blocker to full check: Arm64CompareOperands.lean:139:2 and the further recorded obligations; focused builds passed.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0. This is a proof-only task; no production worktree was created.
Raw evidence: /workspaces/kprog-raw/formal203/ and the three completed group logs under /workspaces/kprog-raw/formal202/; check-evidence.tar.gz retains their completed focused-build logs and the recovery evidence. The running full-check log remains in raw storage.
