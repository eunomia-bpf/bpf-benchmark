bab435f61e34e7c7abd39f159705b1978f385e81 — Align GOT reader proof with exported pointer temporary.
Production changes: 0 lines. Proof changes: 1 module, 5 added/5 removed lines; all 25 existing theorem names retained; added theorems 0; added proof placeholders 0.
The GOT Source read continuation, result environment, reader and writer forms, and writer expression-list proof use _t'625, matching exported Clight label10.
Predecessor dependent build exited 1 at Arm64CiliumCallerGOTSource.lean:126:96 (read_form), with write_form at 129:111. Both pass in the current focused build.
Focused GOT Source build passed; exit code 0; finished 2026-12-06T20:28:37.429986+00:00. Source launch HEAD is recorded separately; the proof bytes built are committed in bab435f61e34e7c7abd39f159705b1978f385e81.
Dependent build: exit code 1; PID 329360 finished 2026-12-06T20:29:31.694760+00:00; targets MOVADRPWrite, MOVADRPFrames, ConfigLdpWrite. Outputs: /workspaces/kprog-raw/formal239/dependents-status.json and dependents-build.log.
Dependent first failing obligation: kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigBytePrefix.lean:124:4, width call-step proof. Further obligations appear at :153:4 and :228:2, with tag_read declaration at :221:8.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check after this proof change: not started; follows the dependent stage.
Exact next step: Migrate Arm64CiliumCallerConfigBytePrefix.lean beginning with the width call-step proof at line 124, matching its width-call temporary to the exported Clight body; address the related obligations at lines 153 and 228. Preserve every theorem name, focused-build ConfigBytePrefix, commit the proof group, then rebuild MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite. On dependent success run make check once in the background.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Raw evidence: /workspaces/kprog-raw/formal239/. Receipt: kprog/results/verify-tasks/formal239/.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Checker acceptances unchanged; counts above are proof inventory.
Background jobs: none. The named step ends with the next failing obligation recorded with its file and line.
Receipt commits: ba4797070ac6927106365cc0f8b6908c2d8dfcb9 — Record GOT Source proof migration and dependent build status; 091b099bfe3cfb638222bbc615a084b377e31106 — Record dependent proof failure after GOT Source migration.
