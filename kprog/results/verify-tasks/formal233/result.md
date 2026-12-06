7aca2334cb3cfd05a95a49a0f72a90629355a0b2 — Align second STP offset proof with exported prefix and bindings.
d6211c1a74c94ccfa569cc887df812cd2048a01c — Align second STP numeric offset proof with exported bindings.
5d605a7169887012fe69fc2bce53a4c3ce116da7 — Align second STP word reader proof with exported load bindings.
72bb73ba0f8bedeb67ea3c6c11986543efdf2a54 — Align second STP tag reader proof with exported load bindings.
3b2a265e9df94202ad4b7275d464095d1d27eb36 — Derive second STP scalar materialization through exported tag pair.
Production changes: 0 lines. Proof changes: 5 modules, 159 added/134 removed lines; all 116 existing theorem names kept; 2 pair-evaluation lemmas added; added proof placeholders: 0.
SecondOffset uses actual statements 618/619, first-loop 512/513 and temporaries 545/546. SecondOffsetNumeric uses temporaries 555-558 and branches 524-526. Word19 uses temporaries 14202/14203/559; Tag19 uses 14200/14201/560.
Scalar19 extracts the actual tag-pair assignment and nested alternatives; scalar tag zero computes pair value 40, which selects the scalar path. It frames the pair temporary and composes 17 scalar steps / 68 reader steps.
Focused builds passed in dependency order: SecondOffset, SecondOffsetNumeric, Word19, Tag19, Scalar19. The full check next reached WriteTag19.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4795 -> 571/4797; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2 at source commit 3b2a265e9df94202ad4b7275d464095d1d27eb36, 2026-12-06T18:23:23.579136+00:00–2026-12-06T18:23:26.521565+00:00.
Exact next step: Migrate Arm64CiliumCallerMOVSTPWriteTag19.lean:47-62 and its frame/read equalities from temporaries 14272/14273/567 to actual 14196/14197/563. Focused-build WriteTag19, then follow its dependents in dependency order, keeping every theorem name. Propagate Scalar19 pair framing and its 68 reader steps through downstream compositions where required, then run make check.
Blocker: Arm64CiliumCallerMOVSTPWriteTag19.lean:62:83 source type mismatch; :55:8 reader_source is not a definitional equality. Current exported GPR19 tag-reader binding evidence is retained in Part005; no production change is required.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal233/. Receipt: kprog/results/verify-tasks/formal233/.
Bytecode generation, comparison and loads do not apply to this proof-only task. Application checker acceptances are unchanged; the counts above are proof inventory.
Background jobs: none; full make check PID 175401 finished with exit 2.
