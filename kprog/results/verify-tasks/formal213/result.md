f158877a41 — Migrate the memset store preparation and guard extraction.
0b5a3f82db — Pass the extracted memset tag-index observation to store execution.
Production changes: 0 lines. Proof changes: 2 modules, 23 added/14 removed lines; all 23 existing theorem names retained, one width-rest decomposition theorem added; proof placeholders added: 0.
Focused Arm64MemsetStoreRoute and Arm64MemsetStoreExecution builds pass; the latter completes all 382 jobs.
Store preparation tracks the separately assigned stack tag index; preparation 19 -> 22 transitions; execution 37 -> 40 transitions.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Full make check exited 2 at 2026-12-06T14:05:59Z; completed wrapper PID 61194; source commit 0b5a3f82db03caf65ae2d92741959739a41e874f.
Environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19; LEAN_NUM_THREADS=2.
First reported failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerMemOffset.lean:56:98, body decomposition type mismatch; related extractor failure at :40:16 and two dependent failures at :268:97.
Additional failing obligation: KProgFormal/ClightRefinement/Arm64MemsetWriteLoop.lean:247:2, original_reads plus loop start has 168+4 transitions while the statement expects 168.
Exact next step: migrate Arm64CiliumCallerMemOffset's actual body decomposition at :40/:56 and its dependent bindings, then propagate the 172-transition original memset prefix in Arm64MemsetWriteLoop; focused-build each group before the next full check.
Completion criterion reached: the migrated store-route group passes focused builds, and the full check's first failing obligation is recorded with file and line.
No background jobs remain.
Raw evidence: /workspaces/kprog-raw/formal213/. Receipt: kprog/results/verify-tasks/formal213/.
This proof-only task uses the shared tree as its brief directs; it has no production worktree, bytecode generation, byte comparison, checker load or timing run.
