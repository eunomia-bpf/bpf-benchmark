65329f1d8db0c5838c1df24101864ea19e896d04 — Use entry-relative cells in the ANDN/BT memory frame oracle.
Production changes: 0 lines. Formal harness: 3 added / 3 removed lines. Lean sources unchanged.
Predecessor make check: PID 726909, exit 2, source c68650918005f1e4d2b3faa2a38c4af85233397d.
First terminal failure: kprog/formal/Makefile:59, executing build/test_x86_andn_bt_memory_frame_host; exit status 139.
Stale fixture cells: kprog/formal/oracles/test_x86_andn_bt_memory_frame_host.c:47,52,55 held host addresses for stack-tagged RDX/RDI.
All three cells now use signed entry-base offsets (160-512). Every numeric CPU comparison, defined flag, complete buffer and raw register/tag comparison is retained.
Focused CPU comparison: PID 753711, exit 0; 3,891,200 cases passed under undefined-behavior sanitization.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest; no Lean source changed since the predecessor full-check source.
Full make check: PID 754783, running at handoff; source 65329f1d8db0c5838c1df24101864ea19e896d04; started 2026-12-07T00:37:22.696174+00:00.
Exact next step: after PID 754783 exits, read /workspaces/kprog-raw/formal255/check-status.json once. Record success with the inventory if exit 0; otherwise address the first reported obligation or host fixture in dependency order, naming its file and line.
Expected finish: approximately 15 minutes after start; check-status.json records completion.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal255/; full check output: check-build.log; completion: check-status.json. Prior check evidence and focused outcome are retained in receipt archives.
Formal-only task: bytecode generation, bsame comparison, guest loads and worktree landing do not apply. Retained bytecode verdicts unchanged.
Blockers: no external blocker. Full make check remains in progress; session ends with the stage running.
