9b44525ce9eae4b3ba486a5c5fb9482e4051511e — Use entry-relative cells in the MOV memory frame oracle.
Production changes: 0 lines. Formal harness: 2 added / 2 removed lines. Lean sources unchanged.
Predecessor make check: PID 786285, exit 2, source 52e1d31133b7bc611f77d6cc4dd45ec49988b0c3.
First terminal failure: kprog/formal/Makefile:63, executing build/test_x86_mov_memory_frame_host; exit status 139.
Fixture cells at kprog/formal/oracles/test_x86_mov_memory_frame_host.c:44,48 held host addresses for stack-tagged registers.
Both cells now use signed entry-base offsets (160-512). All register/tag/flag comparisons, complete buffers, and direct/interpreter comparisons are retained.
Focused sanitized CPU comparison: PID 813638, exit 0; 3,657,728 cases passed, including 2,432 live XDP RSP cases.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest; no Lean source changed since the predecessor full-check source.
Full make check: PID 814968, running at receipt observation; source 9b44525ce9eae4b3ba486a5c5fb9482e4051511e; started 2026-12-07T01:03:06.522007+00:00.
Expected finish: approximately 15 minutes after start; check-status.json records completion.
Exact next step: after PID 814968 exits, read /workspaces/kprog-raw/formal257/check-status.json once. Record success with the inventory if exit 0; otherwise address the first reported obligation or host fixture in dependency order, naming its file and line.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal257/; full check output: check-build.log; completion: check-status.json. Prior check evidence and focused outcome are retained in receipt archives.
Formal-only task: bytecode generation, bsame comparison, guest loads and worktree landing do not apply. Retained bytecode verdicts unchanged.
Blockers: no external blocker. Full make check remains in progress; session ends with the stage running.
