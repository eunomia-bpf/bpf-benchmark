a5aea3771d — Migrate ordinary move, memset and caller entry proof bindings.
76ab7f8202 — Propagate ordinary move and memset source transition counts.
d084e5ddef — Propagate caller continuations and ordinary move proof counts.
45597018a5 — Migrate dependent caller, memset and memcpy proof bindings.
Production changes: 0 lines. Proof changes: 27 modules, 48 added/48 removed lines; all 155 theorem names preserved; added proof placeholders: 0.
Ordinary move path: 211/208 -> 213/210; scalar read call: 76 -> 78; two-read memset entry: 164 -> 168; memset first-write entry: 172 -> 176.
Caller continuation bindings: entry/helper/ABI 9375 -> 9377; header 9374 -> 9376. The tag-source proofs bind the actual ___a64_stw_tag_index.
The LINK source part stays 9370 and memcpy transfer prefix stays 132 + 40 = 172; both files equal the task baseline. Diagnostic attempts remain recorded.
Predecessor formal209 make-check.exit = 2 was read without repeating its run. Its first obligation was Arm64ProgramEntryOrdinaryMovePath.lean:78:30.
The first focused three-module build passed. The second built both migrated direct dependents and reached the next helper obligation. Subsequent focused builds migrated caller and native-prefix dependencies; focused5.exit = 1 reports the next obligations below.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Make check is running; wrapper PID 231046; source commit 45597018a52f3a27469d77d63df67fef97bf702d. Estimated finish 2026-12-06T13:10:00Z.
Full-check environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Outputs: /workspaces/kprog-raw/formal210/make-check.{log,exit,commit,started,finished}; first-obligation.txt is written when the stage exits. The receipt keeps a snapshot and all five focused-build logs and exits.
Exact next step: read make-check.exit and first-obligation.txt when PID 231046 exits, without repeating this run. Migrate Arm64MemsetByteGates.lean:112:101 (last_eval) and :154:78 (crossing_eval): their source expressions use ___a64_stw_tag_index, while their proofs still bind ___a64_stw_index. Carry the actual tag counter through the downstream gate/store proofs while preserving the separate byte address counter. The next caller obligation from focused5 is Arm64CiliumCallerSPAlignment.lean:34:36, :45:15, :38:8, :63:10 and :93:61: locate the current temporary from the extracted alignment source and migrate the old _t'14578 binding. Focused-build and commit each group, preserving theorem names, then launch make check on the changed proofs.
Completion blocker: next proof obligations recorded; the full check remains running at 2026-12-06T13:01:11.232180+00:00.
Raw evidence: /workspaces/kprog-raw/formal210/. This proof-only task has no production worktree, bytecode generation, byte comparison, checker load or timing run.
