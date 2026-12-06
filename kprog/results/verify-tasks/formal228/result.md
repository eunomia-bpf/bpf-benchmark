6732c5f8d73a9538600942f04eb9503f336c23f2 — Align MOV STP memory-offset proof with exported statements
79c6db4818d7b7789340257e8498534d223e61f3 — Align MOV STP numeric offset proof with exported bindings
Production changes: 0 lines. Proof changes: 2 modules, 67 added/67 removed lines; all 56 existing theorem names preserved; added proof placeholders: 0.
Focused MOVSTPMemOffset and MOVSTPMemOffsetNumeric builds passed.
Direct dependent MOVSTPWord20 build: exit 1; reader_source obligation at :61:8, with rfl mismatch at :68:69.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2.
Check source commit: 79c6db4818d7b7789340257e8498534d223e61f3.
Exact next step: Migrate Arm64CiliumCallerMOVSTPWord20.reader_source at :61-68 and selected reader bindings at :49-58 to the exported temporary names, preserve every theorem name, focused-build Word20 followed by Tag20 and Scalar20 in dependency order, commit each passing group, then run make check. Retain this full-check exit 2 and its log with the source commit.
Blocker: Arm64CiliumCallerMOVSTPWord20.lean:61:8 exported reader source equality.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal228/. Receipt: kprog/results/verify-tasks/formal228/.
The assigned proof step ended at the first failing dependent obligation. No bytecode generation or load applies.
Background jobs: none; full make check PID 119348 finished with exit 2.
