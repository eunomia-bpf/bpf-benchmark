Formal changes committed and pushed:
2bb49035d47bc61381e7c01f0cdbcaca2063723c — Align the shift-left site proof with the exported arithmetic call (3 added / 3 removed formal lines).
9b10c56d2f14de2670871963a4ff5de217c70422 — Extract the flag continuation from the exported ALU route (5 added / 3 removed formal lines).
Production source changes: 0. New B generations / loads: 0 / 0. Every theorem name and hypothesis is preserved.
Prior full check at 694457be3d: exit 2, first failure kprog/formal/KProgFormal/ClightRefinement/X86ShiftLeftSite.lean:42:4.
Full check at 2bb49035d47bc61381e7c01f0cdbcaca2063723c: exit 2, finished 2026-12-07T15:33:52.559601+00:00. X86ShiftLeftSite built; first failure kprog/formal/KProgFormal/ClightRefinement/X86ShiftLeftRoute.lean:59:0 (body_source definitional equality). Its flag-stage reference was corrected in 9b10c56d2f14de2670871963a4ff5de217c70422.
The completed-check status supersedes the running-PID wording in receipt 5cbaf73210935dfe05469c200700924513cb07a5; its original status already records exit 2.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and 6 scoped witness hashes: 0 / 0 changes. Scoped O1/O2/O4 remain 4/1/1; retained OTel 1/1 and Tracee 4/4 stay recorded.
Latest full make check started 2026-12-07T15:35:28.454322+00:00 at 9b10c56d2f14de2670871963a4ff5de217c70422, taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Completed full check: exit 2 at 2026-12-07T15:35:36.492527+00:00.
Outputs: /workspaces/kprog-raw/formal272/check2-status.json and /workspaces/kprog-raw/formal272/check2-build.log.
Blockers: the latest check failed; its first obligation is recorded in evidence.json.
Exact next step: Record the first failure from /workspaces/kprog-raw/formal272/check2-build.log with its file and line, then continue that formal obligation while preserving every theorem name.
Latest first error: error: KProgFormal/ClightRefinement/X86ShiftLeftCarry.lean:147:75: unsolved goals
