4f2a924a7a — Bind caller copy, table and FMOV proofs to current exports.
65c557bb17 — Migrate caller load prefix, initializer rows and FMOV vector proofs.
Production changes: 0 lines. Proof changes: six modules, 15 added/15 removed lines; all 46 theorem names preserved, added proof placeholders: 0. Existing proof source-step counts unchanged.
First group: halfword-copy statement 1467 -> 1468; table initializers 9382/9380 -> 9384/9382; FMOV destination temporary 2920 -> 2904.
Second group: halfword-prefix statement 1518 -> 1519; first initializer row 9384 -> 9386; FMOV vector-store temporaries 2969/2970/2919 -> 2953/2954/2903.
Predecessor formal207 make check exit 2 was read without rerunning. Its first obligation was Arm64CiliumCallerConfigHalfCopy.lean:21:2. First focused build passed (396 jobs).
formal208 first make check at 4f2a924a7a exited 2; first obligation Arm64CiliumCallerConfigHalfPre.lean:50:2, with Arm64FmovVectorWrite.lean:52:16 and Arm64CiliumCallerInitializers.lean:27:2. Second focused build passed (403 jobs), covering all three next modules.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Second make check is running; wrapper PID 198488, source commit 65c557bb1724dfa4315b427cdc750f9ab47744ef. Expected finish 2026-12-06T13:03:28.850839+00:00 (estimate).
Full-check environment: RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo PATH starts /usr/local/cargo/bin; taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Outputs: /workspaces/kprog-raw/formal208/make-check2.{log,exit,commit,started,finished}; first-obligation2.txt is written when the stage exits.
Exact next step: read make-check2.exit after PID 198488 exits, without repeating the run. The first recorded obligation is KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextALU.lean:24:2: actual label34 ALU source changed. Migrate that file and its successors in dependency order, focused-build and commit each group, then run make check on the changed proofs.
Completion blocker: the next proof obligation is recorded; full-check PID 198488 is still running at the evidence snapshot.
Raw evidence: /workspaces/kprog-raw/formal208/. This proof-only task has no production worktree, B generation, byte comparison, checker load or timing run.
