e403cb2e2a863d56abacf2a77dce60ab70fdfa6a — Align byte-prefix proof with exported width and tag temporaries.
a490bf0cd4c06b24893ebe6f034d45248a238018 — Align byte-copy proof extraction with exported source fragment.
55520efea1683a2645de1767ad2599fd5c4ddc45 — Align copied-byte read proof with exported scalar temporary.
1c48f53ca5d6e5247d2e213e822b58a74222969a — Align byte-address proof with exported pointer temporaries.
Production changes: 0 lines. Proof changes: 4 modules, 25 added/25 removed lines. All 93 existing theorem names retained; added theorems 0; added proof placeholders 0.
Focused builds passed: ConfigBytePrefix (1,023 jobs), ConfigByteCopy (1,024 jobs), ConfigByteCopyRead and ConfigByteFault. Their launch HEADs and finish times are recorded separately in each stage status; proof bytes built are committed in the hashes above.
Dependent build after the four proof groups: exit 1; PID 344177; completed 2026-12-06T20:44:26.629723+00:00; targets MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite.
First failing obligation: kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteDataTagLoop.lean:85:2; tag_run declaration at :77:8.
Full make check: exit 2; PID 344737; completed 2026-12-06T20:44:45.103794+00:00 at source 1c48f53ca5d6e5247d2e213e822b58a74222969a. First failure is ConfigByteDataTagLoop.lean:85:2; another failure is ConfigHalfFaultRun.lean:110:2. The lookup ambiguity check passed; lake build failed before subsequent checks.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Exact next step: migrate ConfigByteDataTagLoop.tag_run at line 85 to exported byte/tag temporaries (the reached state uses _t'14134, _t'14135 and _t'671), preserving every theorem name; focused-build it and continue through its dependents. Then migrate ConfigHalfFaultRun.lean:110:2, focused-build the affected module, rebuild MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite, and run make check once after those groups.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Raw evidence: /workspaces/kprog-raw/formal240/. Receipt: kprog/results/verify-tasks/formal240/.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Existing bytecode acceptances unchanged. Counts above are proof inventory.
Background jobs: none. Both dependent build and full check have finished; the named step ends with the next failing obligation recorded by file and line.
