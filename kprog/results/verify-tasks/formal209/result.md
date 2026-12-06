f20b7f6ca5 — Migrate caller ALU, write tail, defaults and ordinary move proofs.
faec189464 — Migrate caller ALU sequence, pair and label source bindings.
Production changes: 0 lines. Proof changes: seven modules, 11 added/11 removed lines; all 45 theorem names preserved; added proof placeholders: 0.
Caller statement bindings: ALU body 1529 -> 1530, halfword write 1518 -> 1519, defaults tail 9387 -> 9389. Sequence, pair and label dependencies use the same current ALU body.
Ordinary move invocation: 206 -> 208 source transitions, comprising the existing 206-step handler and one call-entry plus one return transition.
Predecessor formal208 make-check2.exit = 2 was read without rerunning. Its first obligation was Arm64CiliumCallerConfigNextALU.lean:24:2.
Focused four-module build passed; successor label build and its sequence/pair dependencies passed (263 jobs).
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Make check is running; wrapper PID 210245; source commit faec1894642dece175c3a408ae707ef1beb8a49d. Estimated finish 2026-12-06T12:45:19+00:00.
Full-check environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Outputs: /workspaces/kprog-raw/formal209/make-check.{log,exit,commit,started,finished}; first-obligation.txt is written when the stage exits.
Exact next step: read make-check.exit and first-obligation.txt after PID 210245 exits, without repeating this run. First observed obligation: KProgFormal/ClightRefinement/Arm64ProgramEntryOrdinaryMovePath.lean:78:30 (application type mismatch after the ordinary-move transition count migration); also reported at :124:27 and Arm64MemsetSource.lean:166:2. Migrate the first recorded obligation and its successors in dependency order, focused-build and commit each group, then run make check on the changed proofs.
Completion blocker: next proof obligation recorded; full-check process still running at 2026-12-06T12:42:47.828163+00:00.
Raw evidence: /workspaces/kprog-raw/formal209/. This proof-only task has no production worktree, B generation, byte comparison, checker load or timing run.
