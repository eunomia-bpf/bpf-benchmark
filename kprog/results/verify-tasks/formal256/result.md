52e1d31133b7bc611f77d6cc4dd45ec49988b0c3 — Use entry-relative cells in the XMM0 memory frame oracle.
Production changes: 0 lines. Formal harness: 2 added / 2 removed lines. Lean sources unchanged.
Predecessor make check: PID 754783, exit 2, source 65329f1d8db0c5838c1df24101864ea19e896d04.
First terminal failure: kprog/formal/Makefile:61, executing build/test_x86_xmm0_memory_frame_host; exit status 139.
Fixture cells at kprog/formal/oracles/test_x86_xmm0_memory_frame_host.c:47,50 held host addresses for stack-tagged registers.
Both cells now use signed entry-base offsets (160-512). Every GPR/tag/flag/vector comparison, complete buffer, and direct/interpreter comparison is retained.
Focused CPU comparison: PID 785347, exit 0; 778,240 cases passed under undefined-behavior sanitization, including 40,960 aligned MOVAPS cases.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest; no Lean source changed since the predecessor full-check source.
Full make check: PID 786285, running at handoff; source 52e1d31133b7bc611f77d6cc4dd45ec49988b0c3; started 2026-12-07T00:50:41.954203+00:00.
The Lean build completed and the check reached check_reference_x86_legacy_shift.py at the handoff observation.
Exact next step: after PID 786285 exits, read /workspaces/kprog-raw/formal256/check-status.json once. Record success with the inventory if exit 0; otherwise address the first reported obligation or host fixture in dependency order, naming its file and line.
Expected finish: approximately 15 minutes after start; check-status.json records completion.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal256/; full check output: check-build.log; completion: check-status.json. Prior check evidence and focused outcome are retained in receipt archives.
Formal-only task: bytecode generation, bsame comparison, guest loads and worktree landing do not apply. Retained bytecode verdicts unchanged.
Blockers: no external blocker. Full make check remains in progress; session ends with the stage running.
