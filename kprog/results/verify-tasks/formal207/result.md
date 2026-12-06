3570a9e2f6 — Bind Cilium writer guard proof to current exported statements.
Proof-only change: guard statement 1708 -> 1709; table-stores statement 1709 -> 1710. Production lines changed: 0; proof lines: 3 added, 3 removed.
Focused Arm64CiliumCallerWriterGuard build passed (exit 0); execute_in, execute and begin_allocated preserved. Added proof placeholders: 0. Source-step counts preserved.
Predecessor header.exit is 1; header.log records Arm64CiliumCallerWriterGuard.lean:77:14 and :81:131. Predecessor make check never started. Its completed header build was read without rerunning it.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
make check is running, wrapper PID 164397. Expected finish 2026-12-06T12:33:33.495690+00:00 (estimate).
Full-check environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Full-check outputs: /workspaces/kprog-raw/formal207/make-check.{log,exit,commit,started,finished}; first-obligation.txt is written when the stage exits.
Exact next step: read make-check.exit without repeating this run. On failure, migrate the first recorded obligation at its file and line and continue in dependency order, focused-build and commit each group. On exit 0, record success with the inventory.
Completion blocker: full-check stage remains running. Raw evidence: /workspaces/kprog-raw/formal207/.
No production worktree, B generation, byte comparison, checker load or timing run belongs to this proof-only task.
