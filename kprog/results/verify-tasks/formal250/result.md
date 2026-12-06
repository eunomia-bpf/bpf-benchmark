1e4c373fff77cbe266a579e41eed86242fa15b00 — Use entry-base offsets in the memory ALU frame oracle.
Production changes: 0 lines. Formal harness: 2 added / 2 removed lines. Lean sources unchanged.
Predecessor make check: PID 593079, exit 2, source 4c961d66fe8b88af7f5b742a72b66aec6c33f980.
First failure: kprog/formal/Makefile:49; assertion kprog/formal/oracles/test_x86_alu_memory_frame_host.c:84.
Failure: CPU op=0 width=8 profile=0 flags=0 li=0 ri=20 got=4 native=202 mask=8d5.
Stack-tagged RDX and RDI fixture initialization now uses signed entry-base offsets (160-512), preserving every CPU comparison and frame invariant.
Focused CPU comparison: PID 614246, exit 0; 8,007,360 cases passed under undefined-behavior sanitization. Candidate hash matches committed harness.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest.
Full make check: PID 618612, running; source 6f23a24c63faede0ede2e5e4b687ea79df11ae96; started 2026-12-06T23:26:00.696148+00:00.
Exact next step: after PID 618612 exits, read /workspaces/kprog-raw/formal250/check-status.json once. Record success with the inventory if exit 0; otherwise migrate the first reported obligation or host fixture in dependency order.
Expected finish: approximately 15 minutes after start; check-status.json records completion.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal250/; full check output: check-build.log; completion: check-status.json.
Formal-only task: bytecode generation, bsame comparison, guest loads and worktree landing do not apply. Retained bytecode verdicts unchanged.
Blockers: no external blocker. Full make check remains in progress.
