de42dcae8d — Align data tag-loop proof with exported scalar temporaries
4bf98a236c — Align halfword fault-run proof with exported source body
6844649b2c — Align byte data-selector proofs with exported context guards
489d2c29a4 — Align halfword fault-input return proof with exported scalar
05b693e3a4 — Align byte read-dispatch proof result environment
7c9815f457 — Align byte data-pointer proof with exported pointer temporaries
b07eaab198 — Align byte read frame proofs with current temporary environments
f499c04e14 — Align byte result-tag proof with exported tag and selector temporaries
Production changes: 0 lines. Proof changes: 8 modules, 65 added/65 removed lines. All 114 existing theorem names retained; added theorems 0; added proof placeholders 0.
Focused builds passed: ConfigByteDataTagLoop, ConfigHalfFaultRun, ConfigByteDataTag, ConfigHalfFaultInput, ConfigByteDataSelect, ConfigByteDataPointer, ConfigByteDataRead and ConfigByteResultTag. Each group was committed and pushed after its focused build.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Raw evidence: /workspaces/kprog-raw/formal241/. Receipt: kprog/results/verify-tasks/formal241/.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Existing bytecode acceptances unchanged.
Concurrent launch: another launch stopped and recorded its overlap receipt at 0ac8a89590da71f4b33e7366452d7d322f57f902; it contributed no proof changes. Its raw logs and separate overlap receipt are retained. launch-baseline.json reconstructs this session's pre-migration baseline from 993c43e4b3 after the overlapping launch overwrote baseline.json.
Dependent build: exit 1; PID 359372; targets MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite. First failing obligation: kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteWriterReady.lean:45:97; another obligation in that module is at :123:2.
Full make check running: PID 359979; source 87d9474a1baf51a41774d6963334c968d9ab993e; started 2026-12-06T20:58:14.770130+00:00. Expected finish within 5 minutes of start. Log /workspaces/kprog-raw/formal241/check-build.log; completion /workspaces/kprog-raw/formal241/check-status.json.
Exact next step: read check-status.json and the first error lines of check-build.log without repeating make check. Migrate ConfigByteWriterReady.source at line 45 and execute at line 123 to the current exported guard and pointer temporaries; preserve every theorem name. Focused-build that module, then rebuild MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite and continue from the next failing obligation. Run the next full check only after those proof groups.
