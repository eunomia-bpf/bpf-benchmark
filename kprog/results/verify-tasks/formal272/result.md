Formal-only changes committed and pushed:
2bb49035d47bc61381e7c01f0cdbcaca2063723c — Align the shift-left site proof with the exported arithmetic call.
9b10c56d2f14de2670871963a4ff5de217c70422 — Extract the flag continuation from the exported ALU route.
33933d4563e5085e52555f72094994f34f9cf99f — Match carry-read temporaries to the exported flag stage.
Production source changes: 0. Formal proof changes: 16 added / 14 removed lines. New B generations / loads: 0 / 0. Every theorem name and hypothesis is preserved.
Check at 694457be3d: exit 2; first failure X86ShiftLeftSite.lean:42:4; corrected by 2bb49035d4.
Check at 2bb49035d4: exit 2; X86ShiftLeftSite built; first failure X86ShiftLeftRoute.lean:59:0; corrected by 9b10c56d2f.
Check at 9b10c56d2f: exit 2; X86ShiftLeftRoute built; first failure X86ShiftLeftCarry.lean:147:75; corrected by 33933d4563.
The completed status above corrects the running-PID wording in receipt 5cbaf73210; its original status already records exit 2.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and 6 scoped witness hashes: 0 / 0 changes. Scoped O1/O2/O4 remain 4/1/1; retained OTel 1/1 and Tracee 4/4 stay recorded.
Latest full make check started 2026-12-07T15:36:58.115089+00:00 at 33933d4563e5085e52555f72094994f34f9cf99f, CPUs 16-19, LEAN_NUM_THREADS=2.
Completed full check: exit 2 at 2026-12-07T15:37:07.457827+00:00.
Outputs: /workspaces/kprog-raw/formal272/check3-status.json and /workspaces/kprog-raw/formal272/check3-build.log.
Blockers: latest full check fails at the recorded formal obligation.
Exact next step: Continue the first obligation at kprog/formal/KProgFormal/ClightRefinement/X86ShiftLeftClassify.lean:68:2 (unsolved goals) from the retained check3-build.log, preserving every theorem name; commit the next formal correction and run make check once in the background.
Latest first failure: error: KProgFormal/ClightRefinement/X86ShiftLeftClassify.lean:68:2: unsolved goals
