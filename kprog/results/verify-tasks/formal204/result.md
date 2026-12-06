Proof commits (production lines changed: 0):
7d4db3ea17 — Align helper setup proofs with the current caller successor.
f618f9baec — Align CNEG and ORN read proofs with current transition counts.
387417d8d6 — Align condition and destination proofs with exported temporary names.
fed1c2dfc7 — Migrate comparison operand and materialization proofs.
8bb3c2a087 — Propagate current comparison transition counts through callers.
The predecessor full make check at e0a8bd7c13 finished at 2026-12-06T10:28:56Z with exit 2; its first obligation was Arm64CompareOperands.lean:139:2. The complete retained log is archived with this receipt.
Focused builds passed for both caller modules, CNEG/ORN readers, CSEL condition, FMOV destination, comparison operands, modified reader, and the dependency chain through CompareRegisters.
All 149 theorem names across 16 changed modules are preserved relative to e0a8bd7c13.
Comparison transitions: LHS 81 -> 83; RHS 139 -> 141; prefix 220 -> 224; branch 293 -> 297; body 413 -> 417; direct call 415 -> 419; caller 419 -> 423.
Modified materialization 17 -> 19; complete scalar read 70 -> 72; modified prefix 75 -> 77; complete modified call 120 -> 122. The exported materialization pair temporary retains value 40.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1 (carried from formal203; scoped witness sources unchanged).
Full make check is running at 8bb3c2a08721e98a6291d90b19a59f603da593cf, wrapper PID 78036. Environment: CPUs 16-19, LEAN_NUM_THREADS=2, RUSTUP_HOME=/usr/local/rustup, CARGO_HOME=/usr/local/cargo, cargo bin first on PATH.
Expected finish: about 5–20 minutes after the start recorded in /workspaces/kprog-raw/formal204/make-check.started. Output: make-check.log; completion: make-check.exit and make-check.finished in that directory.
First observed obligation: Arm64ModifiedLslOneCall.lean:115:2, 4 + 72 + 1 + 41 + 4 = 122 transitions versus the stated 120.
Further observed failing modules: Arm64CnegCondition, Arm64ModifiedNoneCall, Arm64CiliumCallerABIBase, Arm64FmovReadEntry. Each full log remains with this run.
Exact next step: record this make check's completion without repeating it; migrate Arm64ModifiedLslOneCall.lean:115:2 to 122 transitions and its users, then the listed obligations in dependency order, retaining all theorem names. Focused-build and commit each group, then start the next full check.
Blocker to full check: the first obligation and further observed failing modules above. All assigned comparison and initial caller/condition groups are committed and focused-build successfully.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0. Proof-only task; no production worktree created.
Raw evidence: /workspaces/kprog-raw/formal204/. Receipt archive: kprog/results/verify-tasks/formal204/check-evidence.tar.gz. The running full-check log remains in raw storage.
