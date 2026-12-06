6413f8c78d174788be440825e21349586028aec4 — Align STP postindex proof with exported statement bindings.
144192517f088a63cff5a5c6924744944059123b — Align first STP store frame proofs with exported temporaries.
efcb42eb0f3a785f46a823cd3ce1d05ad2f1b505 — Preserve caller offset across scalar pair materialization.
c97035e9aae467324581e144b8dab4ca76ed378a — Preserve second STP reader fields across scalar pair materialization.
Production changes: 0 lines. Proof changes: 4 modules, 26 added/26 removed lines; all 32 existing theorem names kept; added theorems 0; added proof placeholders 0.
Postindex uses exported statements 620/621/622 and temporary 616 throughout execution, result values and frame proofs. FirstStoreTemps supplies current reader/writer temporary arguments and the scalar-pair and tag-index frame arguments. FirstStore and SecondStore carry the scalar-pair frame through the reader offset and width proofs.
Focused builds passed in dependency order: Postindex; FirstStoreFrame; FirstStoreTemps; FirstStore; SecondStore. The full check also built MOVSTPStores.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2 at source commit c97035e9aae467324581e144b8dab4ca76ed378a, 2026-12-06T19:51:24.691555+00:00–2026-12-06T19:51:28.607976+00:00.
First failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPSource.lean:27:104, unknown identifier `_t'14509` in control_frame.
Exact next step: Migrate the control_frame alignment temporary in Arm64CiliumCallerMOVSTPSource.lean:27 from _t'14509 to _t'14433, matching Arm64CiliumCallerMOVSTPAlignment.temp_frame. Focused-build Source and its dependents in dependency order, continue subsequent obligations, then run make check.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal236/. Receipt: kprog/results/verify-tasks/formal236/.
Bytecode generation, comparison and loads do not apply to this proof-only task. Application checker acceptances are unchanged; counts above are proof inventory.
Background jobs: none; full make check PID 290132 finished with exit 2.
