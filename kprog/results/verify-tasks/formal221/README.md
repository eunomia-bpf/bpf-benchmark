020c51483f — Align memcpy reader offset proofs with current exported statement numbering
8fffab57d9 — Carry exported tag-index assignment through memcpy byte-mask proofs
fcd24afb65 — Derive memcpy alignment controls from the exported store continuation
f19c3868c8 — Propagate memcpy tag-index temporaries through store-prefix invariants
Production code changes: 0 lines. Proof changes: 4 modules, 36 added/24 removed lines; all 42 existing theorem names retained; added proof placeholders: 0.
Focused builds: read=0, mask2=0, action2=0, prefix2=0.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Read formal220 full-check exit=2 and completion at 2026-12-06T15:45:28Z without repeating it.
Full make check: exit=2, source commit f19c3868c834090956163c3961097a090f5cd22d; started 2026-12-06T15:59:49Z, finished 2026-12-06T16:00:09Z.
First failing obligation: KProgFormal/ClightRefinement/Arm64MemcpyTagSetup.lean:88:2; tag calculation now reads ___a64_stw_tag_index, while the proof assumes only ___a64_stw_index.
Additional obligation: KProgFormal/ClightRefinement/Arm64MemcpyFlagMemory.lean:85:24; run has 124 transitions and the stated result has 122.
Exact next step: migrate Arm64MemcpyTagSetup.lean:88:2 to the exported tag-index observation, propagate that observation through the memcpy store suffix and prefix callers in dependency order; update Arm64MemcpyFlagMemory.lean:85:24 to the retained 124-step entry run. Focused-build and commit each group preserving every theorem name, then run make check once.
Blockers: the two proof obligations above.
Background jobs: none; PID 47498 completed.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
Raw evidence: /workspaces/kprog-raw/formal221/. Receipt: kprog/results/verify-tasks/formal221/.
This task changes proofs and records only; per-program bytecode generation, comparison and loads are outside its assigned step.
