44ed4ecb9f — Model direct context reads in widening host oracle
Production changes: 0 lines. Formal harness: 4 added / 1 removed lines; Lean sources unchanged.
Predecessor make check: PID 528397, exit 2, source 76ccc986e8; Lean build completed before host fixture failure.
First predecessor failure: kprog/formal/tools/check_reference_x86_movx.py:124; generated sign_high_cwd.c:22 called X86_SIM_L_CTX_FIXED_LOAD, which is defined only for BPF builds.
Host fixture compilation now binds that context read to the existing exact-width memory accessor; BPF compilation retains the BPF definition.
Focused widening check: PID 543598, exit 0; 1415 reference cases, 6144 sign-high hardware comparisons, three BPF compilations passed.
Initial focused invocation used the repository root and exited 2 before executing the check; its log remains in focused-evidence.tar.gz.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. All existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest.
Full make check: PID 544077, running at 2026-12-06T22:51:55.356252+00:00, source 44ed4ecb9f317ccbc45feb65fa52f2a91c806901.
Exact next step: after PID 544077 exits, read /workspaces/kprog-raw/formal247/check-status.json once. Record full make check success with the inventory if exit 0; otherwise address the first reported formal obligation or host fixture in dependency order.
Expected finish: approximately 15 minutes after the 22:50:52Z start; completion is recorded in check-status.json.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal247/; current full-check output: check-build.log; completion: check-status.json.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this formal-only task. Retained bytecode verdicts unchanged.
Blockers: no external blocker.
