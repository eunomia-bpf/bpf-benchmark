f384626677 — Align byte conditional-call proof with exported return temporary
feadfc0170 — Align byte conditional-selection proof with exported guard temporary
8f9ff82a28 — Compose current byte conditional-branch execution count
8975b82f46 — Align second byte width proof with exported return temporary
73da124175 — Align second byte tag proof with current exported temporaries
929d015387 — Align second byte fault proof with current pointer environment
16619d03e9 — Align second byte data-tag proof with exported dispatch temporaries
8ee53614b4 — Align second byte data selection with current dispatch environment
318d03db1b — Align second byte reader pointer proof with exported environment
1c1001a3f3 — Align second byte copy reader with current loaded-value temporary
1eaf7ba3dd — Align second byte read frame proof with current dispatch environment
Production changes: 0 lines. Proof changes: 11 modules, 80 added/80 removed lines. All 159 existing theorem names retained; added theorems 0; added proof placeholders 0.
Every committed proof group passed its focused build and was pushed with the shared-tree receipt helper.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
CBZPair execution count migrated 125 -> 127, composing 4-step entry, 81-step read, 36-step call and 6-step selection.
Previous formal242 make check read once: PID 387039 exited 2; ConfigByteCBZCall.lean:37:71 migrated here.
One unchanged-source fault stage was stopped after its edit command used an incorrect relative path; the corrected source passed its focused build.
Initial focused invocation exited before Lean compilation: this Lake version does not support -j1. Corrected invocation passed; package weakLeanArgs already sets Lean -j1.
Latest dependent stage seconddataread-dependents: PID 414858, exit 1; error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondResultTag.lean:115:2: Tactic `rfl` failed: The left-hand side
Full make check finished with exit 2: PID 415694; source 1eaf7ba3dd43c09c07bb817b1deded28e3c343c7; started 2026-12-06T21:45:19.497354+00:00. Completion recorded in check-status.json. Log /workspaces/kprog-raw/formal243/check-build.log; completion /workspaces/kprog-raw/formal243/check-status.json.
Exact next step: the completed full check was read once and confirms ConfigByteSecondResultTag.lean:115:2; align its tag pointer/value/result temporaries with the exported body, then focused-build its dependents in order MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite. Record success with inventory when make check passes.
Raw evidence: /workspaces/kprog-raw/formal243/. Receipt: kprog/results/verify-tasks/formal243/.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Existing bytecode acceptances unchanged. No external blocker.
