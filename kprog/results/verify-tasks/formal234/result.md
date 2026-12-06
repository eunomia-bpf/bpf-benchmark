df4c2712b1e1765130b4abd571b950d900317741 — Align second STP write-tag reader with exported bindings.
a8703a34d35dfb706f6be726bd04b1730c09bd0c — Align second STP writer-prefix tag binding with export.
33d8fe731cdcd763bb8f9fa3087ab607c08589f6 — Align second STP writer guard with exported source.
b2ae4eef9646e16ec0de206dc3124ce1d4da3491 — Align second STP SP writer with exported bindings.
a2384a89bffc91e06600f904277cb25f2d1125e4 — Model exported second STP tag-index assignment in address proof.
c13a1eea578cfe149193220edeecdc520f34890b — Align second STP writer mask and address composition.
3e007557c7ba1ccf9759a8b6b936ee1f8c8732f9 — Align second STP scalar writer tail with exported temporaries.
Production changes: 0 lines. Proof changes: 7 modules, 143 added/133 removed lines; all 131 existing theorem names kept; added theorems 0; added proof placeholders 0.
WriteTag19 uses exported temporaries 14196/14197/563; WriterPrefix19 uses 564; WriterGuard19 uses 14193/615/614/570 and exported SP statement bindings 540-543/613; WriterSP19 carries the same SP bindings.
WriterAddress19 models the exported stw_tag_index assignment, adds its result binding and frame condition, and derives 21 original steps. WriterMask19 uses 572-574 and composes address21/mask31/store3 as 55 steps. WriterScalar19 uses 576/579.
Focused builds passed in dependency order: WriteTag19, WriterPrefix19, WriterGuard19, WriterSP19, WriterAddress19, WriterWord19 (unchanged), WriterMask19, WriterScalar19.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4797 -> 571/4797; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2 at source commit 38db0a88f501c1987adb7669f0ba774a2683d770, 2026-12-06T18:36:30.054184+00:00–2026-12-06T18:36:39.221346+00:00.
Exact next step: Migrate Arm64CiliumCallerMOVSTPWriterTagIndex19.lean:32-38 from stw_index to exported stw_tag_index, and :39-71 from volatile-load temporary 584 to exported temporary 580. Propagate the separate tag-index value through its input/read lemmas and downstream compositions; add a companion address tag-index value lemma if required while preserving index24 and every existing theorem name. Focused-build TagIndex19 and its dependents in dependency order, then run make check.
Blocker: Arm64CiliumCallerMOVSTPWriterTagIndex19.lean:38:88 source type mismatch (:32:8 body_source is not a definitional equality); :71:26 also fails after_source. The first assignment reads stw_tag_index in the export; the theorem currently reads stw_index. Production code is unchanged.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal234/. Receipt: kprog/results/verify-tasks/formal234/.
Bytecode generation, comparison and loads do not apply to this proof-only task. Application checker acceptances are unchanged; counts above are proof inventory.
Background jobs: none; full make check PID 188653 finished with exit 2.
