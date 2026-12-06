bab435f61e34e7c7abd39f159705b1978f385e81 — Align GOT reader proof with exported pointer temporary.
Production changes: 0 lines. Proof changes: 1 module, 5 added/5 removed lines; all 25 existing theorem names retained; added theorems 0; added proof placeholders 0.
The GOT Source read continuation, result environment, reader and writer forms, and writer expression-list proof use _t'625, matching exported Clight label10.
Predecessor dependent build exited 1 at Arm64CiliumCallerGOTSource.lean:126:96 (read_form), with write_form at 129:111. Both pass in the current focused build.
Focused GOT Source build passed; exit code 0; finished 2026-12-06T20:28:37.429986+00:00. Source launch HEAD is recorded separately; the proof bytes built are committed in bab435f61e34e7c7abd39f159705b1978f385e81.
Dependent build: running; PID 329360; targets MOVADRPWrite, MOVADRPFrames, ConfigLdpWrite. Live outputs: /workspaces/kprog-raw/formal239/dependents-status.json and dependents-build.log. Expected finish within about 10 minutes unless a further obligation requires migration.
Dependent first failing obligation: none recorded at receipt time.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check after this proof change: not started; follows the dependent stage.
Exact next step: Read /workspaces/kprog-raw/formal239/dependents-status.json and dependents-build.log after PID 329360 exits. On success run make check once in the background from /workspaces/repository/kprog/formal; otherwise migrate the first failing obligation in dependency order. Preserve every theorem name; focused-build and commit each proof group.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Raw evidence: /workspaces/kprog-raw/formal239/. Receipt: kprog/results/verify-tasks/formal239/.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Checker acceptances unchanged; counts above are proof inventory.
Background job: PID 329360; stage dependents.
