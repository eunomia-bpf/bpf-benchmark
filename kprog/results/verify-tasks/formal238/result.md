92ca406f020151384431c20810c929e15bbca2fd — Align ADRP width proof with exported return temporary.
Production changes: 0 lines. Proof changes: 1 module, 2 added/2 removed lines; all 29 existing theorem names retained; added theorems 0; added proof placeholders 0.
Arm64CiliumCallerMOVADRPSource widthCont and widthEnv use _t'619, matching the exported Clight width-call destination and subsequent read.
Previous full make check at 2eb029a5c4b806165ddea1601635d988fcb57934 finished with exit code 2. First obligation: Arm64CiliumCallerMOVADRPSource.lean:73:93 (width_ready_bound); related obligation at 76:73 (width_leave_bound). Both pass in the current focused build.
Focused Source build passed (996 jobs), exit code 0, finished 2026-12-06T20:18:02.844947+00:00.
Dependent build: running; PID 316796; targets MOVADRPWrite, MOVADRPFrames, ConfigLdpWrite. Outputs: /workspaces/kprog-raw/formal238/dependents-status.json and dependents-build.log.
Dependent first failing obligation: none recorded at receipt time.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check after this proof change: not started; follows the dependent stage.
Exact next step: Read /workspaces/kprog-raw/formal238/dependents-status.json and dependents-build.log after PID 316796 exits. If successful, run the full make check once in the background; otherwise migrate the first failing obligation in dependency order. Preserve every existing theorem name and commit each focused proof group.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Raw evidence: /workspaces/kprog-raw/formal238/. Receipt: kprog/results/verify-tasks/formal238/.
Focused build status records the shared HEAD at launch; the proof bytes built are committed in 92ca406f020151384431c20810c929e15bbca2fd.
Bytecode generation, bsame comparison and loads do not apply to this proof-only task. Checker acceptances unchanged; counts above are proof inventory.
Background job: PID 316796; expected finish within about 10 minutes unless an obligation requires migration.
