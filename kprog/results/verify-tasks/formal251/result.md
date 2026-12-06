cc8e4355ba18d9728a8b49685e137665b6e53fa9 — Use entry-relative cells in the source ALU frame oracle.
Production changes: 0 lines. Formal harness: 6 added / 5 removed lines. Lean sources unchanged.
Predecessor make check: PID 618612, exit 2, source 6f23a24c63faede0ede2e5e4b687ea79df11ae96.
First failure: kprog/formal/Makefile:51, executing build/test_x86_alu_source_frame_host; segmentation fault.
Stale fixture cells: kprog/formal/oracles/test_x86_alu_source_frame_host.c:44,48 held host pointers for stack-tagged RDX/RDI.
Both cells now use signed entry-base offsets (160-512). The reference expects qword ADD/SUB to preserve stack tags and entry-relative raw cells.
Every numeric CPU comparison, defined flag, complete buffer and register comparison is retained.
Offset-only candidate: PID 643058, exit 1; CPU register mismatch op=0 width=8 dst=2 reg=2 profile=0 li=0 ri=0. This identified the stale tag expectation.
Final focused CPU comparison: PID 643682, exit 0; 9,105,408 cases passed under undefined-behavior sanitization. Final source hash matches committed harness.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest; no Lean source changed between full-check source commits.
Full make check: PID 645239, running at handoff; source 93a5fa995062ee3c105eac29e15f51bea42de1d1; started 2026-12-06T23:37:53.423149+00:00.
Exact next step: after PID 645239 exits, read /workspaces/kprog-raw/formal251/check-status.json once. Record success with the inventory if exit 0; otherwise address the first reported obligation or host fixture in dependency order, naming its file and line.
Expected finish: approximately 15 minutes after start; check-status.json records completion.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal251/; full check output: check-build.log; completion: check-status.json. Prior check evidence and both focused outcomes are retained in receipt archives.
Formal-only task: bytecode generation, bsame comparison, guest loads and worktree landing do not apply. Retained bytecode verdicts unchanged.
Blockers: no external blocker. Full make check remains in progress; session ends with the stage running.
