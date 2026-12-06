4c961d66fe8b88af7f5b742a72b66aec6c33f980 — Exercise ARM alias regression through program renderer.
Production changes: 0 lines. Formal harness: 1 added / 1 removed line. Lean sources unchanged.
Predecessor make check: PID 556165, exit 2, source a5034406fd8ef3411dc78e888176d44220377cfc.
First failure: kprog/formal/tools/check_reference_arm64.py:1116 called the retired encoder.indirect_targets API (AttributeError).
The negative NEGS alias fixture now uses render_program, matching the positive fixture and preserving the expected unbounded indirect target at 0xc.
Focused AArch64 reference check: PID 585046, exit 0; candidate SHA-256 matches the committed harness.
Focused results: 1280 thread-pointer states, 64 native encodings, 7 wire/decode refusals; 45312 logical-immediate encodings, 48384 complete states, 1580 reserved-field refusals; 3860 internal-control/PC-address cases passed.
Positive MOVZ/NEGS rendering passed; the stale-target negative fixture retained its expected ValueError.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 predecessor migrated proof-module hashes match their retained manifest.
Full make check: PID 593079, running; source 4c961d66fe8b88af7f5b742a72b66aec6c33f980; started 2026-12-06T23:14:57.331114+00:00.
Exact next step: after PID 593079 exits, read /workspaces/kprog-raw/formal249/check-status.json once. Record success with the inventory if exit 0; otherwise migrate the first reported obligation or host fixture in dependency order.
Expected finish: approximately 15 minutes after start; check-status.json records completion.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal249/; full check output: check-build.log; completion: check-status.json.
Formal-only task: bytecode generation, bsame comparison, guest loads and worktree landing do not apply. Retained bytecode verdicts unchanged.
Blockers: no external blocker. Full make check remains in progress.
