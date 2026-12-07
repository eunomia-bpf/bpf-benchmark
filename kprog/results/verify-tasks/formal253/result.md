79259b4e037d77ef5336d48d030e397340d358f4 — Use entry-relative cells in the BMI frame oracle.
Production changes: 0 lines. Formal harness: 3 added / 3 removed lines. Lean sources unchanged.
Predecessor make check: PID 670787, exit 2, source 27c0e54ffc551d4500da53a055a8d7a9eaf09f5e.
First terminal failure: kprog/formal/Makefile:55, executing build/test_x86_bmi_memory_frame_host; segmentation fault.
Stale fixture cells: kprog/formal/oracles/test_x86_bmi_memory_frame_host.c:50,55,58 held host addresses for stack-tagged RDX/RDI.
All three cells now use signed entry-base offsets (160-512). Every numeric CPU comparison, defined flag, complete buffer and raw register/tag comparison is retained.
Focused CPU comparison: PID 696326, exit 0; 11,907,072 cases passed under undefined-behavior sanitization.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest; no Lean source changed since the predecessor full-check source.
Full make check: PID 697005, running at handoff; source f5419c1151e0a28f465f12733b7ef23fbafd5b99; started 2026-12-07T00:06:04.876215+00:00.
Exact next step: after PID 697005 exits, read /workspaces/kprog-raw/formal253/check-status.json once. Record success with the inventory if exit 0; otherwise address the first reported obligation or host fixture in dependency order, naming its file and line.
Expected finish: approximately 15 minutes after start; check-status.json records completion.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal253/; full check output: check-build.log; completion: check-status.json. Prior check evidence and focused outcome are retained in receipt archives.
Formal-only task: bytecode generation, bsame comparison, guest loads and worktree landing do not apply. Retained bytecode verdicts unchanged.
Blockers: no external blocker. Full make check remains in progress; session ends with the stage running.
