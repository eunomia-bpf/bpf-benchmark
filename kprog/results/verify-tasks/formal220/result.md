79c7be1ba9 — Align payload address proofs with exported tag-index temporaries
941a196a38 — Derive memcpy offset proof decomposition from the exported continuation
bb2820b99b — Carry exported tag-index observations through writer suffix proofs
Proof commits above were completed by formal219 and retained on master after the restart; formal220 resumes the interrupted full check. New production/proof changes in formal220: 0 lines.
Retained proof changes: 8 modules, 81 added/75 removed lines; all 124 existing theorem names retained; added proof placeholders: 0.
Focused builds retained: payload.exit=0, setup.exit=0, chain.exit=0; original evidence under /workspaces/kprog-raw/formal219/.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check: running, source commit 9312d28d11d8938bdb705756ffc8ed19349862e7; first reported obligation: error: KProgFormal/ClightRefinement/Arm64MemcpyStoreMask.lean:22:2: original memcpy byte-mask route changed.
Environment: /usr/local/cargo/bin first on PATH, RUSTUP_HOME=/usr/local/rustup, CARGO_HOME=/usr/local/cargo, taskset CPUs 16-19, LEAN_NUM_THREADS=2. Two Lean build jobs observed, each using -j1.
Background wrapper PID: 24717. Expected outputs: /workspaces/kprog-raw/formal220/make-check.log, make-check.exit and make-check.finished. Estimated finish: within 20 minutes of the check start, subject to the remaining obligations.
Exact next step: Read the existing full-check completion without rerunning it, then migrate Arm64MemcpyStoreMask.lean:22:2 (original memcpy byte-mask route changed) in dependency order and focused-build that proof group, preserving every theorem name.
Blockers: error: KProgFormal/ClightRefinement/Arm64MemcpyStoreMask.lean:22:2: original memcpy byte-mask route changed.
Raw evidence: /workspaces/kprog-raw/formal220/. Receipt: kprog/results/verify-tasks/formal220/.
This task changes proofs and records only; per-program bytecode generation, comparison and loads are outside its assigned step.
