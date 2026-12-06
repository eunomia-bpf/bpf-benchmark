acb39ba527 — Align paired load width call proof temporary
4720e9c3ed — Align paired load arithmetic operand proof temporaries
fca86aa073 — Align paired load arithmetic result proof environments
76ccc986e8 — Align paired load comparison and branch proof temporaries
Production changes: 0 lines. Proof changes: 14 modules, 92 added/92 removed lines.
All 97 existing theorem names retained; added theorems 0; added proof placeholders 0.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Focused build passed for the complete dependent chain through ConfigHalfFault and ConfigLdpEntryTie (dependents exit 0). Earlier intermediate build verdicts are retained below.
Aligned width-call and dependent arithmetic proof temporaries with the current Clight export.
Stage width: PID 517341, exit 0; source HEAD e75fc8040a39e710723b7202a3e09559400a88c7; log /workspaces/kprog-raw/formal246/width-build.log.
Stage addoperands: PID 519552, exit 0; source HEAD acb39ba52745c97fd2fb80bc7b805406c9500a78; log /workspaces/kprog-raw/formal246/addoperands-build.log.
Stage addresult: PID 520283, exit 1; source HEAD 4720e9c3ed41d25b7d01c3244f1f03124ef606a5; log /workspaces/kprog-raw/formal246/addresult-build.log.
Stage addresult-aligned: PID 522264, exit 1; source HEAD 4720e9c3ed41d25b7d01c3244f1f03124ef606a5; log /workspaces/kprog-raw/formal246/addresult-aligned-build.log.
Stage dependents: PID 522706, exit 0; source HEAD 4720e9c3ed41d25b7d01c3244f1f03124ef606a5; log /workspaces/kprog-raw/formal246/dependents-build.log.
Stage check: PID 528397, running; source HEAD 76ccc986e8e8ce8b52a0831d37e7afce0dbfce23; log /workspaces/kprog-raw/formal246/check-build.log.
Exact next step: read completion for check (PID 528397). Record full make check success with the inventory if exit 0; otherwise migrate the first reported obligation in dependency order.
Expected completion: within approximately 15 minutes; status files beside the logs record exit codes and finish times.
Environment: /usr/local/cargo/bin first on PATH; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; CPUs 16-19; LEAN_NUM_THREADS=2; Lean modules use -j1.
Bytecode generation, bsame comparison, stock-checker loads and worktree landing do not apply to this proof-only task. Retained bytecode acceptances unchanged. No external blocker.
Raw evidence: /workspaces/kprog-raw/formal246/. Receipt: kprog/results/verify-tasks/formal246/.
