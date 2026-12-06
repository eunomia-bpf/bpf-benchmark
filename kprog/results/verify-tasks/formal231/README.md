MOV STP inner writer proof migration

fa27ea6362b9a3e27f9b96e4d2f2d1445b7c5b46 — Align MOV STP inner writer address proof with exported tag index assignment.
f7b6cd239646dde3316b09932c2787a823113fc8 — Align MOV STP writer mask proof with exported temporary bindings.
949c112f2a45a7bb61e50bb5d3586348a43c5ac0 — Align MOV STP scalar writer proof with exported tag and guard bindings.
4a77cf59eda091efa1a5ea1bcf83c98a21a321b1 — Align MOV STP tag index proof with exported writer index binding.
Production changes: 0 lines. Proof changes: 4 modules, 82 added/72 removed lines; all 70 existing theorem names kept; added proof placeholders: 0.
WriterAddress20 models the exported tag-index assignment, its temporary frame and 21 execution steps. WriterMask20 uses bindings 501/502/503 and composes 55 address/store steps. WriterScalar20 uses bindings 505/508. WriterTagIndex20 reads the exported tag-index temporary.
Focused builds passed in dependency order: WriterAddress20, WriterWord20 (unchanged), WriterMask20, WriterScalar20, WriterTagIndex20.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4795 -> 571/4795; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2 at source commit 4a77cf59eda091efa1a5ea1bcf83c98a21a321b1, 2026-12-06T17:55:55Z–17:56:03Z.
Exact next step: Migrate Arm64CiliumCallerMOVSTPWriterTag20.load_source/copy_source at :54-55 to the exported temporary binding and from_index at :228 to the tag-index premise; focused-build WriterTag20 and following dependents in dependency order, preserving every theorem name, then run make check.
Blocker: Arm64CiliumCallerMOVSTPWriterTag20.lean:54:8 definitional equality for load_source; related copy_source :55:8 and application mismatch :228:94 (stack-index premise supplied where tag-index premise is required).
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal231/. Receipt: kprog/results/verify-tasks/formal231/.
The assigned inner-writer proof step and following mask/scalar/tag-index groups finished; the first following failing obligation is recorded. Bytecode generation, comparison and loads do not apply to this proof-only task.
Background jobs: none; full make check PID 150588 finished with exit 2.
