447e58b279 — Model direct context reads in division host oracle
Production changes: 0 lines. Formal harness: 4 added / 2 removed lines; Lean sources unchanged.
Predecessor make check: PID 544077, exit 2, source 44ed4ecb9f; Lean build completed before host fixture failure.
First predecessor failure: kprog/formal/tools/check_x86_divide_handler.py:55; generated divide_8_reg.c:22 called X86_SIM_L_CTX_FIXED_LOAD, which lacked a host definition.
Host division fixtures now bind that context read to the existing exact-width memory accessor in both native compile paths; BPF compilation retains its definition.
Focused division check: PID 554563, exit 0; 18432 hardware comparisons, nine valid BPF compilations, nine expected fault-marker checks, and two narrow-result controls passed.
Focused check used baseline 345a2d737a plus the migration.patch retained here; its candidate SHA-256 matches the committed harness.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. All existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest.
Full make check: PID 556165, running; source a5034406fd8ef3411dc78e888176d44220377cfc; started 2026-12-06T23:01:13.010521+00:00.
Exact next step: after PID 556165 exits, read /workspaces/kprog-raw/formal248/check-status.json once. Record full make check success with the inventory if exit 0; otherwise migrate the first reported obligation or host fixture in dependency order.
Expected finish: approximately 15 minutes after its start; check-status.json records completion.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal248/; full check output: check-build.log; completion: check-status.json.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this formal-only task. Retained bytecode verdicts unchanged.
Blockers: no external blocker.
