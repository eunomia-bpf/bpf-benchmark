Formal-only changes committed and pushed:
c80734598cc848e041c7640bccd9ab1c6e7164c9 — Align the shift-left classifier proof with the current export.
efe34e0cefa6a38add0f1ad9ea5282c2bee6bfbc — Align the shift flag source proof with the current export.
869114fef5c50230b24e430b94035cf542364bf3 — Align the shift zero-flag proof with the current export.
Production source changes: 0. Formal proof changes: 13 added / 13 removed lines. New B generations / loads: 0 / 0. Every theorem name and incoming hypothesis is preserved.
Targeted builds: classifier passed; flag inputs passed; ZF source alignment first exposed its pointer temporary, then ZF passed after alignment.
Prior full check at 33933d4563: exit 2; X86ShiftLeftClassify.lean:68:2, corrected by c80734598c.
Check1 at c80734598c: exit 2 before proofs because the Rust environment was absent; check2 used the predecessor environment.
Check2 at c80734598c: exit 2; first failure X86ShiftFlagInputs.lean:394:0, corrected by efe34e0cef.
Check3 at efe34e0cef: exit 2; first failure X86ShiftFlagZF.lean:32:0, corrected by 869114fef5.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and 6 scoped witness hashes: 0 / 0 changes. Scoped O1/O2/O4 remain 4/1/1; retained OTel 1/1 and Tracee 4/4 stay recorded.
Latest full make check at 869114fef5c50230b24e430b94035cf542364bf3: exit 2 at 2026-12-07T15:50:29.929805+00:00.
Outputs: /workspaces/kprog-raw/formal273/check4-status.json and /workspaces/kprog-raw/formal273/check4-build.log.
Latest first failure: error: KProgFormal/ClightRefinement/X86ShiftFlagSF.lean:106:0: Not a definitional equality: the left-hand side
Blockers: latest full check has reached the recorded formal obligation.
Exact next step: Continue the first obligation at kprog/formal/KProgFormal/ClightRefinement/X86ShiftFlagSF.lean:106 from /workspaces/kprog-raw/formal273/check4-build.log, preserving every theorem name and incoming hypothesis; align the proof with the current Clight export, commit with csub/commit.sh, and run make check once in the background.
