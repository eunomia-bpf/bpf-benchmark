44130dafdc64ed768939f22433a8b26ab340c86f — Align MOV STP tag writer proof with exported load and tag index bindings.
513b4bc2172315c7bb0f0503c31056a047046a75 — Align MOV STP writer tail proof with exported SP read and tag index.
f483210921df7622eda97a2a6fc8266d69b92de9 — Compose MOV STP writer suffix proof with reached tag index bindings.
Production changes: 0 lines. Proof changes: 3 modules, 22 added/20 removed lines; all 34 existing theorem names kept; added proof placeholders: 0.
WriterTag20 uses exported load/copy temporary 509 and the reached tag-index premise. WriterTail20 uses exported SP temporary 14215 and carries the tag index. WriterSuffix20 derives tag index 16 from the actual address assignment, frames that assignment, uses scalar guard temporary 508 and composes 116 internal steps (44 + 55 + 17).
Focused builds passed in dependency order: WriterTag20, WriterTail20, WriterSuffix20. The following combined dependent build exited 1 at SecondOffset.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4795 -> 571/4795; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2 at source commit 827e6e0e5e7e9537f4e3f4f518a3c0786793034b, 2026-12-06T18:08:52.739955+00:00–2026-12-06T18:08:56.089578+00:00.
Exact next step: Migrate Arm64CiliumCallerMOVSTPSecondOffset.lean:20-36 statement extraction from s_trusted_arm64_arm64_sim_xdp_613 to its current exported prefix, then migrate its source equalities at :49-66 and :201-209; focused-build SecondOffset, SecondOffsetNumeric and following dependents in dependency order, preserving every theorem name, then run make check.
Blocker: Arm64CiliumCallerMOVSTPSecondOffset.lean:21:2, actual caller memory-offset prefix changed (constructor mismatch during statement extraction). Related definitional equalities fail at :49-66 and :201-209.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal232/. Receipt: kprog/results/verify-tasks/formal232/.
The assigned load/copy/tag-index proof step and following tail/suffix groups finished; the first following failing obligation is recorded. Bytecode generation, comparison and loads do not apply to this proof-only task.
Background jobs: none; full make check PID 161329 finished with exit 2.
