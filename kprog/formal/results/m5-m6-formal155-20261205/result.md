Proof-only migration follows the current caller export.
45217d15095d96cdd3eb525a4c9f722b9b2c7436 Align second STP offset proof with the current caller export
6e3af02ffc66a3a6e4ec0589f0b0bf42375410f1 Align second STP numeric offset proof with current identifiers
513698a6b7e72bfb9f06943d64b5e27935e963fa Align second STP register-reader proof with current export
Proof changes: 104 additions / 104 deletions; production changes: 0. Three commits pushed.
Application inventory (modules/theorems), before -> after: Cilium 568/4735 -> 568/4735; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused builds pass: second offset 949 jobs; second numeric offset 950 jobs; register reader 951 jobs.
The second-offset input prefix retains its original 25 steps, composing with first-store exit/selection in 30 steps. Numeric offset retains its original 44 steps and complete frame.
closure155 exited 1 at Arm64CiliumCallerMOVSTPSecondOffsetNumeric.lean:68:103 (obsolete identifiers); its migration passes the focused build.
closure155b exited 1 at Arm64CiliumCallerMOVSTPWord19.lean:68:69 (source-layout equality timeout with obsolete identifiers); its migrated source-layout and execution proofs pass the focused build.
Ordered confirmation PID 142129 runs closure155c, then full155, then check155, stopping at the first failed stage. Raw logs and status files: /workspaces/kprog-raw/formal155/{closure155c,full155,check155}.{log,rc}.
Expected finish: closure within several minutes; later stages depend on its outcome.
Next step: Read closure155c.rc and its first error; if it passes, inspect full155.rc and check155.rc. Migrate the next first failing obligation and rerun ordered confirmation, or record all three passing stages. Preserve every existing run.
Receipt: kprog/formal/results/m5-m6-formal155-20261205. No worktree created for this proof-only task.
