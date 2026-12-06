aff9478dc5 — Align paired load width proof with exported return temporary
d47f0aa3bc — Align paired load overlap proof with exported selection temporaries
5bb3e986a1 — Align second byte result tag proof with exported temporaries
9fe61d5fe7 — Align paired load setup proof with exported index temporary
e3f30b9994 — Align second byte post write proof with exported pointer result
683d171c9e — Align second byte writer guard with exported temporaries
c59d51469b — Align second byte read write frame with current pointer environment
8b4358dc0c — Align second byte writer call with current guard environment
Production changes: 0 lines. Proof changes: 8 modules, 51 added/51 removed lines.
All 85 existing theorem names retained; added theorems 0; added proof placeholders 0.
Every committed group passed its focused build and was pushed with the shared-tree receipt helper.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Migrated the second-byte tag and scalar-selection environments, preservation and call guards, pointer frame, post-write result temporary and paired-load width return, setup index and overlap selector.
Two initial launches used relative paths from the formal directory and rebuilt unchanged source (secondresulttag and ldpwidth); both failure logs are retained. The corrected edits passed.
Stage secondresulttag: PID 423986, exit 1; source HEAD fd54111d974293003edaff40bafaba529d4f2288; log /workspaces/kprog-raw/formal244/secondresulttag-build.log.
Stage secondresulttag-focused: PID 424338, exit 1; source HEAD fd54111d974293003edaff40bafaba529d4f2288; log /workspaces/kprog-raw/formal244/secondresulttag-focused-build.log.
Stage secondresulttag-aligned: PID 424790, exit 0; source HEAD fd54111d974293003edaff40bafaba529d4f2288; log /workspaces/kprog-raw/formal244/secondresulttag-aligned-build.log.
Stage secondresulttag-dependents: PID 425192, exit 1; source HEAD 5bb3e986a1529745a16c0db735521312d97c1da1; log /workspaces/kprog-raw/formal244/secondresulttag-dependents-build.log.
Stage secondwriterready: PID 425839, exit 0; source HEAD 30dd83acad99f8a28a0ce1a97bdb23c0031853d3; log /workspaces/kprog-raw/formal244/secondwriterready-build.log.
Stage secondwriterready-dependents: PID 426626, exit 1; source HEAD 683d171c9e2aaae794193b0ede7140479ac1b02e; log /workspaces/kprog-raw/formal244/secondwriterready-dependents-build.log.
Stage secondwritercall: PID 451301, exit 0; source HEAD aa98738e1387de1f75dfc037e5879060d0e1ac21; log /workspaces/kprog-raw/formal244/secondwritercall-build.log.
Stage secondwritercall-dependents: PID 465920, exit 1; source HEAD 8b4358dc0c2654000914fe254248ada231964e39; log /workspaces/kprog-raw/formal244/secondwritercall-dependents-build.log.
Stage secondreadwrite: PID 466647, exit 0; source HEAD 8b4358dc0c2654000914fe254248ada231964e39; log /workspaces/kprog-raw/formal244/secondreadwrite-build.log.
Stage secondreadwrite-dependents: PID 467051, exit 1; source HEAD c59d51469ba2125c1fda378bcb4adb636771d41f; log /workspaces/kprog-raw/formal244/secondreadwrite-dependents-build.log.
Stage secondpost: PID 467464, exit 0; source HEAD 84be000e6d2daf697f27280fa6b047466c39f08b; log /workspaces/kprog-raw/formal244/secondpost-build.log.
Stage secondpost-dependents: PID 468092, exit 1; source HEAD e3f30b99946c7398810e296bc051e70b8cfd7e10; log /workspaces/kprog-raw/formal244/secondpost-dependents-build.log.
Stage ldpwidth: PID 469321, exit 1; source HEAD e3f30b99946c7398810e296bc051e70b8cfd7e10; log /workspaces/kprog-raw/formal244/ldpwidth-build.log.
Stage ldpwidth-focused: PID 469733, exit 0; source HEAD e3f30b99946c7398810e296bc051e70b8cfd7e10; log /workspaces/kprog-raw/formal244/ldpwidth-focused-build.log.
Stage ldpwidth-dependents: PID 470535, exit 1; source HEAD aff9478dc5947dbac1aa7b31d558832d6a95ba21; log /workspaces/kprog-raw/formal244/ldpwidth-dependents-build.log.
Stage ldpsetup: PID 471666, exit 0; source HEAD aff9478dc5947dbac1aa7b31d558832d6a95ba21; log /workspaces/kprog-raw/formal244/ldpsetup-build.log.
Stage ldpsetup-dependents: PID 473097, exit 1; source HEAD 9fe61d5fe767bc0b86fbe9413d4c26bb905c895b; log /workspaces/kprog-raw/formal244/ldpsetup-dependents-build.log.
Stage ldpoverlap: PID 473683, exit 0; source HEAD 9fe61d5fe767bc0b86fbe9413d4c26bb905c895b; log /workspaces/kprog-raw/formal244/ldpoverlap-build.log.
Stage check: PID 474378, exit 2; source HEAD d47f0aa3bcf878ee35e455baa3cb1f73aa6887ef; log /workspaces/kprog-raw/formal244/check-build.log.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpFault.lean:115:2: Tactic `rfl` failed: The left-hand side.
Exact next step: migrate Arm64CiliumCallerConfigLdpFault.lean:115:2 by aligning the fault-tag temporary and tag-table environment with the current Clight export; focused-build MOVADRPWrite, MOVADRPFrames and ConfigLdpWrite in dependency order, then run make check and record success with the inventory.
No background jobs remain.
Raw evidence: /workspaces/kprog-raw/formal244/. Receipt: kprog/results/verify-tasks/formal244/.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; taskset CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Retained bytecode acceptances unchanged. No external blocker.
