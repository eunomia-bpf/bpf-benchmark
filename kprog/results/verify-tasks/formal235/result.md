fe3f7ed1de6e00653be9f056e55fd05188237a68 — Align second STP tag-index proof with exported read.
b10bf141a4772039bacf9e11e0306fbf75c326e6 — Propagate exported second STP tag-index value into tag store.
de4d64057ae871938a9f2f983b258318e51f4367 — Align second STP tail with exported tag-index and SP bindings.
de35133ebc0feaf6cba36a628559796a15f97f18 — Carry second STP tag-index binding through writer suffix.
Production changes: 0 lines. Proof changes: 5 modules, 37 added/28 removed lines; all 56 existing theorem names kept; added theorem tag_index24; added proof placeholders 0.
WriterTagIndex19 reads exported stw_tag_index and uses volatile temporary 580. WriterTag19 carries that input and temporary. WriterAddress19 supplies tag_index24 beside the preserved index24. WriterTail19 uses SP temporary 14176. WriterSuffix19 derives tag-index24 through the address, mask and scalar frames, uses scalar temporary 579, and composes 44+55+17 as 116 steps.
Focused builds passed in dependency order: WriterTagIndex19; WriterAddress19 through WriterTag19; WriterTail19; WriterSuffix19.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4797 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2 at source commit de35133ebc0feaf6cba36a628559796a15f97f18, 2026-12-06T18:49:31.684940+00:00–2026-12-06T18:49:34.347043+00:00.
Exact next step: Migrate Arm64CiliumCallerMOVSTPPostindex.lean:34-40 from statement bindings 615/616/617 to exported 620/621/622, and temporary 620 to exported 616 throughout the proof. Focused-build Postindex and its dependents in dependency order, then run make check.
Blocker: Arm64CiliumCallerMOVSTPPostindex.lean:38:89 body_source type mismatch (:34:8 not a definitional equality); :40:68 zero_source also fails (:39:16 not a definitional equality). Exported bindings observed in KProgFormal/Clight/Arm64CiliumCallerParts/Part005.lean:12066-12075. Production code is unchanged.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal235/. Receipt: kprog/results/verify-tasks/formal235/.
Bytecode generation, comparison and loads do not apply to this proof-only task. Application checker acceptances are unchanged; counts above are proof inventory.
Background jobs: none; full make check PID 239462 finished with exit 2.
