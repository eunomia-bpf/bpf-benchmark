Proof commits (production lines changed: 0):
da7dbd4d6a — Align ADD dispatch temporary environments with current Clight export.
2404a2f5ee — Align caller default and next-pair boundaries with current export.
Focused builds: 2/2 passed; four changed proof modules; all 29 theorem names preserved.
ADD transition counts remain 29 after the width call and 39 for the whole dispatch; five comparison temporaries now use the current export identifiers.
Caller proofs use half-result sequence 1529 and default tail 9387; the enclosing loop proof uses sequence 1529.
Full make check at 2404a2f5ee6f9f55f61d149b296bbd44c11f3d23: running; wrapper PID 823987, make PID 823990, child PID(s) 824008.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64AddRegisterOperands.lean:277:2: Type mismatch.
Additional observed obligations: Arm64AddImmediateOperands.lean:179:2 and :216:2; Arm64MulDispatch.lean:140:4.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1; all six retained witness source hashes match.
Environment: CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Raw evidence: /workspaces/kprog-raw/formal200/; check-evidence.tar.gz preserves focused builds, the final predecessor check, and the full-check snapshot.
Exact next step: Read /workspaces/kprog-raw/formal200/make-check.exit and final make-check.log. Migrate Arm64AddRegisterOperands.lean:277:2 first, then Arm64AddImmediateOperands.lean:179:2 and :216:2, and Arm64MulDispatch.lean:140:4 in dependency order; propagate current temporary identifiers and transition counts through their callers, focused-build and commit each group, preserving theorem names. Include any additional obligations in the completed log, then run make check once.
Background output: /workspaces/kprog-raw/formal200/make-check.log, make-check.exit and make-check.finished. Started 2026-12-06T09:32:10Z; estimated completion within 10 minutes of launch (estimate only).
Blocker to full check: the dependent proof obligations named above; all modules from the predecessor's final failure list now focused-build successfully.
Generated B: 0; comparisons: 0; stock-checker loads: 0; timing runs: 0.
