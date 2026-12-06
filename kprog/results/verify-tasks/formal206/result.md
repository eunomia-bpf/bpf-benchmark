Proof commit; production lines changed: 0.
d553d8a5b2 — Bind Cilium LINK writer proof to its current exported source part.
The LINK label is in exported statement 9370, replacing the stale reference to 9368. Its token is 88 and label is _arm64_l_54.
Focused Arm64CiliumCallerLinkSite build passed; both theorem names preserved, added proof placeholders 0.
Application proof inventory (modules/theorems), before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1; scoped witness sources unchanged.
Predecessor propagation exited 1 at Arm64CiliumCallerLinkSite.lean:17:2; header.sh also exited 1 at the same obligation before the correction.
The corrected header build is running, wrapper PID 127344. Outputs: /workspaces/kprog-raw/formal206/header.{log,exit}.
Continuation PID 129150 runs /workspaces/kprog-raw/formal206/continue-check.sh. It starts the prepared make-check.sh exactly once when header.exit is 0, or records the first header obligation otherwise.
Full-check outputs: /workspaces/kprog-raw/formal206/make-check.{log,exit,commit,started,finished}; first-obligation.txt records the first Lean error after completion.
Exact next step: read header.exit and make-check.exit without rerunning either build. If an obligation is recorded, migrate that file and line, focused-build and commit it. If make check passes, record success and the unchanged inventory.
Running-stage estimated completion: 2026-12-06T11:38:10.562692+00:00 (estimate). Only the background stages remain; no completed build is repeated.
Full-check completion remains pending. No production worktree, generated B, byte comparisons, checker loads or timing runs in this proof-only task.
Raw evidence: /workspaces/kprog-raw/formal206/. Receipt logs preserve the predecessor failure, focused success and running header snapshot.
