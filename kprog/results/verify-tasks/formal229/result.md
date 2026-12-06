82afb51792cfb7762b5a7e73c29f8b4134bf992d — Align MOV STP word reader proof with exported temporary bindings
6814e42c8c769b5d57cd86df0260021013b2b090 — Align MOV STP tag reader proof with exported temporary bindings
599e4669a3bee5cb191da2a8daac3bcc340e2f80 — Align MOV STP scalar materialization proof with exported tag pair
Production changes: 0 lines. Proof changes: 3 modules, 77 added/52 removed lines; all 56 existing theorem names preserved; 2 evaluation lemmas added; added proof placeholders: 0.
Word20 and Tag20 use the current exported temporary bindings. Scalar20 follows the exported tag-pair assignment and branch, tracks its pair temporary (40 for scalar tag 0), and proves 17 materialization steps and 68 combined reader/materialization steps.
Focused Word20, Tag20 and Scalar20 builds passed. Direct dependent WriteTag20 build: exit 1 at reader_source :55:8, with rfl mismatch :62:80.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4795; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: exit 2. Source commit: 599e4669a3bee5cb191da2a8daac3bcc340e2f80.
Exact next step: Migrate Arm64CiliumCallerMOVSTPWriteTag20.reader_source at :55-62 and its selected reader/result bindings to the current exported temporaries, preserve every theorem name, focused-build WriteTag20 and its dependents in dependency order, commit each passing group, then run make check.
Blocker: Arm64CiliumCallerMOVSTPWriteTag20.lean:55:8 exported reader source equality.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal229/. Receipt: kprog/results/verify-tasks/formal229/.
The assigned reader/scalar proof step finished and the first following failing obligation is recorded. Bytecode generation, comparison and loads do not apply to this proof-only task.
Background jobs: none; full make check PID 129421 finished with exit 2.
