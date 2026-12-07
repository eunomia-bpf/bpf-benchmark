e88668da7c88305ae90a9cdf40eff72ba7fdeaee — Use entry-relative cells in the bit-memory frame oracle.
Production changes: 0 lines. Formal harness: 3 added / 3 removed lines. Lean sources unchanged.
Predecessor make check: PID 697005, exit 2, source f5419c1151e0a28f465f12733b7ef23fbafd5b99.
First terminal failure: kprog/formal/Makefile:57, executing build/test_x86_bit_memory_frame_host; bus error.
Stale fixture cells: kprog/formal/oracles/test_x86_bit_memory_frame_host.c:45,50,53 held host addresses for stack-tagged RDX/RDI.
All three cells now use signed entry-base offsets (160-512). Every numeric CPU comparison, defined flag, complete buffer and raw register/tag comparison is retained.
Focused CPU comparison: PID 725367, exit 0; 5,369,856 cases passed under undefined-behavior sanitization.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest; no Lean source changed since the predecessor full-check source.
Full make check: PID 726909, running at handoff; source c68650918005f1e4d2b3faa2a38c4af85233397d; started 2026-12-07T00:19:42.635093+00:00.
Exact next step: after PID 726909 exits, read /workspaces/kprog-raw/formal254/check-status.json once. Record success with the inventory if exit 0; otherwise address the first reported obligation or host fixture in dependency order, naming its file and line.
Expected finish: approximately 15 minutes after start; check-status.json records completion.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal254/; full check output: check-build.log; completion: check-status.json. Prior check evidence and focused outcome are retained in receipt archives.
Formal-only task: bytecode generation, bsame comparison, guest loads and worktree landing do not apply. Retained bytecode verdicts unchanged.
Blockers: no external blocker. Full make check remains in progress; session ends with the stage running.
