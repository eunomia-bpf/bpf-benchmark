Proof commits (production lines changed: 0):
c702da305f — Propagate current MOV read transition counts through caller proofs (six modules).
1e82074af4 — Align caller temporary and initializer proofs with current exports (three modules).
Final focused builds: 2/2 passed; nine changed proof modules; all 62 theorem names preserved.
Full make check at 1e82074af43d2abab9ce57b40151a613f99e05e0: running; wrapper PID 814778, make PID 814782, lake PID 814793.
First failing obligation observed: Arm64AddImmediateDispatch.lean:128:4 (zero transitions remain before the target state).
Additional observed obligations: Arm64AddImmediateDispatch.lean:175:4; Arm64CiliumCallerConfigNextPair.lean:73:32.
Diagnostics at receipt snapshot: five across two modules; final completion remains in make-check.exit.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1; all six retained witness source hashes match.
Environment: CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Raw evidence: /workspaces/kprog-raw/formal199/; receipt check-evidence.tar.gz preserves the focused logs and full-check snapshot.
Exact next step: Read /workspaces/kprog-raw/formal199/make-check.exit and final make-check.log; migrate Arm64AddImmediateDispatch.lean:128 and :175 to the current reader transition counts, then propagate those callers. Inspect Arm64CiliumCallerConfigNextPair.lean:73 against the now-current half-result sequence and migrate its count. Focused-build and commit each group, preserving theorem names; run make check once after the group.
Background output: /workspaces/kprog-raw/formal199/make-check.log, make-check.exit and make-check.finished. Started 2026-12-06T09:24:21Z; estimated completion 09:30Z (estimate only).
Blocker to full check: the dependent proof obligations named above; all six initially named failing modules now focused-build successfully.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
