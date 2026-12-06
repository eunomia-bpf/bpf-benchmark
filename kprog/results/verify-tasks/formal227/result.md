4a213da9b55e89493cce565e4d6947f079a07aba — Align MOV STP alignment proof with exported stack temporary
Production changes: 0 lines. Proof changes: 1 module, 6 added/6 removed lines; all 20 existing theorem names preserved; added proof placeholders: 0.
Focused MOVSTPAlignment build passed; execution and frame goals discharged with exported _t'14433.
Direct dependent MOVSTPMemOffset build: exit 1; first obligation at :21:2, actual caller memory-offset prefix changed.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2; source commit 4a213da9b55e89493cce565e4d6947f079a07aba.
First recorded obligation: Arm64CiliumCallerMOVSTPMemOffset.lean:21:2: actual caller memory-offset prefix changed.
Exact next step: Migrate MOVSTPMemOffset.parts at :21-26 from s_trusted_arm64_arm64_sim_xdp_500 to the exported statement reached after MOVSTPAlignment; align its source equalities at :49-66 and :201, preserve every theorem name, focused-build it and its dependents, commit each passing proof group, then run make check.
Background jobs: none; make check PID 106325 finished.
Blocker: MOVSTPMemOffset statement extraction and source bindings; diagnostics retained in check-status.json.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal227/. Receipt: kprog/results/verify-tasks/formal227/.
The assigned proof step ended at the first failing dependent obligation. No bytecode generation or load applies.
