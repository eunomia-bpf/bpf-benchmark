32d34c3e99d874ea616c1924ef8c0b610d8847bf — Align XDP reader choice with exported statement binding
bb85f7490b5e9490d3f5c3db5f5dc5304948dd56 — Align MOV STP prefix with exported successor binding
Production changes: 0 lines. Proof changes: 2 modules, 2 added/2 removed lines; all 47 existing theorem names preserved; added proof placeholders: 0.
Focused builds passed: XDPReaderTag, MOVSTPPrefix, MOVSTPGuards.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2; source commit bb85f7490b5e9490d3f5c3db5f5dc5304948dd56.
First recorded obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPAlignment.lean:46:36: Unknown identifier `_t'14509`
Exact next step: Migrate Arm64CiliumCallerMOVSTPAlignment.lean:46:36 and :107:18 from the missing exported temporary _t'14509; align the source binding at :51-56 and discharge :118:60, keeping every theorem name. Focused-build Alignment and its dependents, commit the proof group, then run make check.
Background jobs: none.
Blocker: MOVSTPAlignment has stale exported temporary and source bindings; diagnostics are retained in check-status.json.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal226/. Receipt: kprog/results/verify-tasks/formal226/.
The assigned step covers proofs and records; no bytecode generation or load applies.
