3dbcb2d5fc0444e17068292166b069e7c8429f29 — Align MOV STP write tag reader proof with exported temporary bindings.
2da3e816fc5b972f14092ab4140a119b9211e74b — Align MOV STP writer prefix proof with exported reader and ABI bindings.
6f0abb96a24c1cec46333933bb93372158d82330 — Align MOV STP writer guard proof with exported branch bindings.
1ce95f36b66ffe7399d8db94c8d1c5d6c86ebdaf — Align MOV STP stack writer proof with exported selector and loops.
Production changes: 0 lines. Proof changes: 4 modules, 71 added/71 removed lines; all 72 existing theorem names kept; added proof placeholders: 0.
WriteTag20 uses exported pointer/byte/result bindings 14235/14236/492. WriterPrefix20 uses tag/ABI/result bindings 493/14232/544. WriterGuard20 uses branch/selector bindings 544/543/499. WriterSP20 uses selector 499 and exported loop statements 434/435/436.
Focused builds passed in dependency order: WriteTag20, WriterPrefix20, WriterGuard20, WriterSP20. Direct dependent WriterAddress20 records the next obligation.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4795 -> 571/4795; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2 at source commit 1ce95f36b66ffe7399d8db94c8d1c5d6c86ebdaf, 2026-12-06T17:41:10Z–17:41:19Z.
Exact next step: Migrate Arm64CiliumCallerMOVSTPWriterAddress20.inner_source at :48-53 to the current exported inner writer statement, preserve every theorem name, focused-build WriterAddress20 and its dependents in dependency order, commit each passing group, then run make check.
Blocker: Arm64CiliumCallerMOVSTPWriterAddress20.lean:48:8 definitional equality for inner_source; related rfl mismatch :53:16.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal230/. Receipt: kprog/results/verify-tasks/formal230/.
The assigned reader proof step and following prefix/guard/SP groups finished; the first following failing obligation is recorded. Bytecode generation, comparison and loads do not apply to this proof-only task.
Background jobs: none; full make check PID 137970 finished with exit 2.
