Formal-only changes committed and pushed:
a144504c9ce22732772bfc138d7dcd73610091fa — Align the shift sign-flag proof with the current export.
ec345b07babb8bf27edadd9f469316eddb280eff — Align the shift carry-flag proof with the current export.
Production source changes: 0. Formal proof changes: 8 added / 8 removed lines. New B generations / loads: 0 / 0.
Every theorem name and incoming hypothesis is preserved in both changed modules; signature-comparison.json records the comparison.
Targeted SF and CF builds passed under taskset CPUs 16-19 with LEAN_NUM_THREADS=2 and the Rust environment present.
Full check 1 at 22ee5a8a25335bf96212d06acfc060b8839f02b0: exit 2, first failure X86ShiftFlagCF.lean:54:0; corrected by ec345b07ba.
Full check 2 at ec345b07babb8bf27edadd9f469316eddb280eff: exit 2, first failure X86ShiftFlagOF.lean:76:100: unsolved goals.
Full check 2 finished 2026-12-07T16:22:50.767409+00:00. No background jobs remain from this task.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and 6 scoped witness hashes: 0 / 0 changes. Scoped O1/O2/O4 remain 4/1/1. Retained OTel 1/1 and Tracee 4/4 stay recorded.
Evidence: kprog/results/verify-tasks/formal274/; full raw logs and statuses: /workspaces/kprog-raw/formal274/.
Blocker: make check has reached the next formal obligation at X86ShiftFlagOF.lean:76:100.
Exact next step: Read check2-failure.json and the first error context in /workspaces/kprog-raw/formal274/check2-build.log; continue the OF internal execution proof at kprog/formal/KProgFormal/ClightRefinement/X86ShiftFlagOF.lean:76 against the current exported temporary environment, preserving theorem names and incoming hypotheses; commit the formal-only group with csub/commit.sh and run make check in the background with the Rust environment present.
