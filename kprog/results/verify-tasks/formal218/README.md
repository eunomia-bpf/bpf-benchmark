48719d39f1 — Align memcpy length proofs with the 78-step scalar read.
ec1a4595e9 — Migrate memory-writer mask decompositions to current exports.
4f80e22748 — Carry memcpy and writer step counts through dependent proofs.
daeafde67c — Align MOV writer unmaterialization with exported return binding.
Production changes: 0 lines. Proof changes: 7 modules, 47 added/45 removed lines; all 155 existing theorem names retained; added proof placeholders: 0.
Focused builds pass for Arm64MemcpySource, both MemoryWriterMask modules, Arm64MemcpyLoopState, Arm64MemcpyProgramEntry, and both MemoryWriterUnmaterialize modules. Source read/entry counts: 78/85; memcpy loop/program entry counts: 122/124; ordinary mask advance: 126; MOV address/mask/store: 55; ordinary unmaterialization advance: 171.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4793 -> 571/4793; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check exited 2 at source commit daeafde67cb40ee32a8522af75e0524d63f088aa; wrapper PID 127523 finished. The suffix build stops at the payload import obligation.
Environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
First full-check failing obligation: Arm64CiliumCallerMemoryWriterPayload.lean:33:94, statement_source. The actual exported payload address uses ___a64_stw_tag_index, while the current address definition and its index observation use ___a64_stw_index (two diagnostics).
Other failing module: Arm64MemcpyStackSetup.lean:68:2, original memcpy offset setup changed (87 diagnostics).
Exact next step: migrate ordinary and MOV MemoryWriterPayload address definitions to the exported tag-index temporary, derive its zero observation from Address.resultEnv through the mask and unmaterialization frames, then rebuild the payload/tag/suffix chain in dependency order. Next migrate the changed Arm64MemcpyStackSetup offset decomposition at line 68. Focused-build and commit each passing group; run the full check once after those fixes.
Raw evidence: /workspaces/kprog-raw/formal218/. Committed receipt: kprog/results/verify-tasks/formal218/.
Background jobs: none. The recorded full-check obligation and inventory complete this bounded step.
Proof-only task: no production code changes, bytecode generation, byte comparison, checker load, timing or paper change; proof changes committed directly in the shared formal tree as directed by the task.
