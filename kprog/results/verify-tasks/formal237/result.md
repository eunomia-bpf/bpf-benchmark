2eb029a5c4b806165ddea1601635d988fcb57934 — Align STP Source control frame with exported alignment temporary.
Production changes: 0 lines. Proof changes: 1 module, 1 added/1 removed line; all 6 existing theorem names kept; added theorems 0; added proof placeholders 0.
control_frame supplies _t'14433, matching Arm64CiliumCallerMOVSTPAlignment.temp_frame.
Focused builds passed: Source (972 jobs), WordBytes (973 jobs). The full check builds subsequent dependents in dependency order.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: running at source commit 2eb029a5c4b806165ddea1601635d988fcb57934, started 2026-12-06T20:01:46.627782+00:00; PID 300112.
First failing obligation: none recorded at receipt time.
Exact next step: Read /workspaces/kprog-raw/formal237/check-status.json and check.log after PID 300112 exits. Record a successful full check with this inventory, or migrate the first failing obligation in dependency order. Commit that completion receipt without repeating the check.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal237/. Receipt: kprog/results/verify-tasks/formal237/.
Bytecode generation, comparison and loads do not apply to this proof-only task. Checker acceptances unchanged; counts above are proof inventory.
Background job: PID 300112; output /workspaces/kprog-raw/formal237/check.log and check-status.json; expected finish within about 10 minutes if no earlier obligation fails.
