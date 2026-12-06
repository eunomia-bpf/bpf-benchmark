Proof-only migration of GOT pointer temporaries to the current caller export.
211487bcafedacbccf47caf0ad827f0958c98768 Align GOT pointer temporaries with current caller export
Proof changes: 5 additions / 5 deletions; production changes: 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4737 -> 568/4737; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
Predecessor closure158 failed at Arm64CiliumCallerGOTSource.lean:126:96; full158 and check158 did not run.
Focused GOT build exit status: 0.
Ordered stage statuses (0 pass, 1 fail, null no completed status): {"closure159": null, "full159": null, "check159": null}.
First failing obligation: None.
Background driver PID 189337; active stage closure159; expected finish approximately 2026-12-06T01:01:10.213265+00:00; raw outputs /workspaces/kprog-raw/formal159.
Next step: Read /workspaces/kprog-raw/formal159/closure159.rc and its log; migrate the first failing proof, focused-build and commit it, then continue closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal159-20261206. Shared-tree proof-only task; no task worktree created.
