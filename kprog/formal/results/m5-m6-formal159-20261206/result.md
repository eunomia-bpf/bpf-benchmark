Proof-only migration of GOT pointer temporaries to the current caller export.
211487bcafedacbccf47caf0ad827f0958c98768 Align GOT pointer temporaries with current caller export
Proof changes: 5 additions / 5 deletions; production changes: 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4737 -> 568/4737; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
Predecessor closure158 failed at Arm64CiliumCallerGOTSource.lean:126:96; full158 and check158 did not run.
Focused GOT build exit status: 0.
Ordered stage statuses (0 pass, 1 fail, null no completed status): {"closure159": 1, "full159": null, "check159": null}.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigBytePrefix.lean:124:4: Tactic `apply` failed: could not unify the conclusion of `fun f optid a al k e le m =>.
No background jobs remain.
Next step: Migrate error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigBytePrefix.lean:124:4: Tactic `apply` failed: could not unify the conclusion of `fun f optid a al k e le m =>; focused-build and commit it, then restart closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal159-20261206. Shared-tree proof-only task; no task worktree created.
