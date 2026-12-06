Proof-only migration follows the current caller export.
513698a6b7e72bfb9f06943d64b5e27935e963fa Align second STP register-reader proof with current export
8db2aa542ddc815adb1fe9d0a99b83f339e22958 Align second STP tag-reader proof with current export
45217d15095d96cdd3eb525a4c9f722b9b2c7436 Align second STP offset proof with the current caller export
6e3af02ffc66a3a6e4ec0589f0b0bf42375410f1 Align second STP numeric offset proof with current identifiers
Proof changes: 129 additions / 129 deletions; production changes: 0. Four proof commits pushed.
Application inventory (modules/theorems), before -> after: Cilium 568/4735 -> 568/4735; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused builds pass: second offset 949 jobs; numeric offset 950; word reader 951; tag reader 952.
The second-offset input prefix retains 25 steps (30 with first-store exit/selection); numeric offset retains 44 steps. Reader executions and complete environment frames follow the current export.
closure155 exited 1 at SecondOffsetNumeric.lean:68:103; closure155b at Word19.lean:68:69; closure155c at Tag19.lean:62:85. Their migrated proofs pass focused builds.
Ordered stage statuses (0 pass, 1 fail, null no completed status): {"closure155d": 1, "full155": null, "check155": null}.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPScalar19.lean:17:2: actual STP scalar materialization changed
No background jobs remain; ordered driver PID 143595 exited.
Raw logs and statuses: /workspaces/kprog-raw/formal155/{closure155d,full155,check155}.{log,rc}.
Next step: Inspect Arm64CiliumCallerMOVSTPTag19.after and migrate Arm64CiliumCallerMOVSTPScalar19.parts at line 17 to its actual scalar-materialization subtree, including the normalized tag and original SP/return conditional. Update its execution, value and frame proofs, focused-build and commit; restart closure, full lake build and make check in order. Preserve every existing run.
Receipt: kprog/formal/results/m5-m6-formal155-20261205. No task worktree created for this proof-only task.
