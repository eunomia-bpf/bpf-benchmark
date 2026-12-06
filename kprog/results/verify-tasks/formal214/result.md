0d776feb6b — Track all 172 memset loop-entry source transitions.
73a9ef7e4e — Align caller memory-offset decomposition with exported fragments.
Production changes: 0 lines. Proof changes: 2 modules, 8 added/8 removed lines; all 48 existing theorem names retained; added proof placeholders: 0.
Focused caller-memory-offset and memset-write-loop builds pass (372 and 391 jobs).
Caller memory-offset references current fragments 49–55 and retains 44 transitions. Memset original_entry propagates 168 input-read plus 4 initializer transitions as 172.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check exited 2 at 2026-12-06T14:17:20Z; completed wrapper PID 73485; source commit 73a9ef7e4e780bde7aa066501dff36e44e5c64e9.
Environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
First full-check failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVR30Word.lean:54:30, unknown temporary _t'14562; related failures name _t'14563.
Direct-dependent build first failure: KProgFormal/ClightRefinement/Arm64CiliumCallerR30Word.lean:53:30, unknown temporary _t'14562.
Additional full-check blocker: KProgFormal/ClightRefinement/Arm64MemsetTagTransferBackedge.lean:82:33, unknown exported fragment s_kprog_arm64_program_memset_119; execution mismatch at :92:4.
Exact next step: migrate the actual R30 reader decomposition and temporary bindings in Arm64CiliumCallerMOVR30Word and Arm64CiliumCallerR30Word, then migrate Arm64MemsetTagTransferBackedge's exported fragment and execution decomposition; focused-build each group before the next full make check.
Completion criterion reached: requested proof migrations pass focused builds, and the full check's first failing obligation is recorded with file and line.
No background jobs remain.
Raw evidence: /workspaces/kprog-raw/formal214/. Receipt: kprog/results/verify-tasks/formal214/.
This proof-only task uses the shared tree as its brief directs; it has no production worktree, bytecode generation, byte comparison, checker load or timing run.
