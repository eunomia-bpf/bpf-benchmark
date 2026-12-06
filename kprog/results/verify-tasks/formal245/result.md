6449f64b5e — Align paired load context call proof temporaries
8145b38db6 — Align paired load read head proof temporaries
854fac41d0 — Align paired load value tag proof environments
15198c6130 — Align paired load fault tag proof with current export
c6760ad3f9 — Align paired load context pointer proof environment
82ced898d8 — Record paired load fault and dependent proof migration
5db763d25b — Align second paired load read head proof temporaries
2cbcfef1ec — Align second paired load pointer and context call proofs
Production changes: 0 lines. Proof changes: 12 modules, 76 added/76 removed lines.
All 167 existing theorem names retained; added theorems 0; added proof placeholders 0.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Focused builds pass for all committed groups and for MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite together (dependents-final exit 0).
Migrated paired-load fault tag, first and second read tag and route environments, context pointer fetch and call return temporaries, and the two value-tag computations.
Stage fault: PID 487212, exit 0; source HEAD e8a1ec9cda18d55abe270976bdf8290725be8c7d; log /workspaces/kprog-raw/formal245/fault-build.log.
Stage dependents: PID 487606, exit 1; source HEAD 15198c6130a5fb4bca5e1052ae72039cd41d37f7; log /workspaces/kprog-raw/formal245/dependents-build.log.
Stage readhead: PID 487863, exit 0; source HEAD 15198c6130a5fb4bca5e1052ae72039cd41d37f7; log /workspaces/kprog-raw/formal245/readhead-build.log.
Stage dependents2: PID 488267, exit 1; source HEAD 8145b38db66f0058cbdb62a56c29ccbd67f0cadd; log /workspaces/kprog-raw/formal245/dependents2-build.log.
Stage xdppointer: PID 490282, exit 0; source HEAD 8145b38db66f0058cbdb62a56c29ccbd67f0cadd; log /workspaces/kprog-raw/formal245/xdppointer-build.log.
Stage dependents3: PID 490621, exit 1; source HEAD c6760ad3f900cf11de8e5989f814467fc9bd6306; log /workspaces/kprog-raw/formal245/dependents3-build.log.
Stage xdpcall: PID 490799, exit 0; source HEAD c6760ad3f900cf11de8e5989f814467fc9bd6306; log /workspaces/kprog-raw/formal245/xdpcall-build.log.
Stage dependents4: PID 491335, exit 1; source HEAD 6449f64b5e708ad2fe6f6cb58d761076b9ec6371; log /workspaces/kprog-raw/formal245/dependents4-build.log.
Stage secondhead: PID 491733, exit 0; source HEAD 6449f64b5e708ad2fe6f6cb58d761076b9ec6371; log /workspaces/kprog-raw/formal245/secondhead-build.log.
Stage secondxdp: PID 494099, exit 0; source HEAD 5db763d25baa58ef5c6bbc7d9fafb87b1ca81af9; log /workspaces/kprog-raw/formal245/secondxdp-build.log.
Stage valuetags: PID 495090, exit 1; source HEAD 2cbcfef1ecf1792fe07b51482061232d065793f3; log /workspaces/kprog-raw/formal245/valuetags-build.log.
Stage valuetags-aligned: PID 496003, exit 0; source HEAD 2cbcfef1ecf1792fe07b51482061232d065793f3; log /workspaces/kprog-raw/formal245/valuetags-aligned-build.log.
Stage dependents-final: PID 498532, exit 0; source HEAD 854fac41d03a1291a61c763fe54ad7585e1e727e; log /workspaces/kprog-raw/formal245/dependents-final-build.log.
Stage check: PID 499054, exit 2; source HEAD 854fac41d03a1291a61c763fe54ad7585e1e727e; log /workspaces/kprog-raw/formal245/check-build.log.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpWidth24.lean:42:104: Application type mismatch: The argument.
Exact next step: align the width-call return temporary in Arm64CiliumCallerConfigLdpWidth24.lean:42:104 with the current Clight export, focused-build ConfigLdpWidth24 and its dependents in dependency order, then run make check and record success with the inventory.
No background jobs remain.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Retained bytecode acceptances unchanged. No external blocker.
Raw evidence: /workspaces/kprog-raw/formal245/. Receipt: kprog/results/verify-tasks/formal245/.
