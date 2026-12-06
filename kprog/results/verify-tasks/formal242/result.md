b35d1099a1 — Align byte writer-ready proofs with exported selector temporaries
80a4de52af — Align byte writer-call proofs with exported guard temporaries
9282f5fd4c — Align byte metadata fault-frame proof with current writer environments
0ff460f03e — Align byte read-write frame proofs with current pointer environments
212e932ac7 — Align byte post-write proof with exported writeback temporary
3ac55c0bae — Align byte conditional-entry proof with exported reader result
314cb48342 — Align byte conditional-read proofs with current reader temporary
Production changes: 0 lines. Proof changes: 7 modules, 40 added/40 removed lines. All 89 existing theorem names retained; added theorems 0; added proof placeholders 0.
Focused builds passed for all migrated modules. Each proof group committed and pushed after its focused build.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
CBZRead.execute step index migrated 79 -> 81, composing 1-step call, 76-step scalar reader and 4-step leave.
Previous formal241 make check read once: PID 359979 exited 2; ConfigByteWriterReady.lean:45:97 and :123:2 migrated in this session.
One call build launched from the repository root exited before Lean compilation with no root toolchain; corrected working directory build passed.
Dependent build PID 385781 exited 1; first obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteCBZCall.lean:37:71: Application type mismatch: The argument
Full make check running: PID 387039; source 656ffb1ace6b6f3d082e18274e2560a524aca5ba; started 2026-12-06T21:21:05.893679+00:00. Expected finish within 5 minutes of start. Log /workspaces/kprog-raw/formal242/check-build.log; completion /workspaces/kprog-raw/formal242/check-status.json.
Exact next step: read check-status.json and the first error lines of check-build.log once, without repeating make check. Continue with the first failing obligation above, focused-build and commit it, then rebuild MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite in dependency order.
Raw evidence: /workspaces/kprog-raw/formal242/. Receipt: kprog/results/verify-tasks/formal242/.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Existing bytecode acceptances unchanged. No external blocker.
