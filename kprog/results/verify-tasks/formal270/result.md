Formal-only fix committed and pushed: 1c349ab1b568136ece86741ac2229aec79209e73 — Preserve module namespaces in preprocessed Clight exports.
Production source changes: 0. Formal recipe changes: 3 added / 3 removed lines. New B generations / loads: 0 / 0.
Prior make check at 5a7f064d1360a3fc53f920dbfb70527a115d39e4 exited 2 at 2026-12-07T13:09:32Z.
First failure: kprog/formal/KProgFormal/ClightRefinement/Arm64NopDeclarations.lean:12:22, unknown Arm64Program.f_kprog_arm64_program_execute.fn_params.
Cause introduced by 5a7f064d1360a3fc53f920dbfb70527a115d39e4: clight-Arm64Program.i changes the generated namespace to Clight_Arm64Program. The same input basename change affects all packaged exports.
Fix: keep the original module basename for preprocessed input. Every theorem name and production file stays as recorded.
Corrected Arm64Program export exits 0; namespace Arm64Program; 17 parts with byte-exact reconstruction.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and six scoped witness hashes: zero changes. Scoped O1/O2/O4 remain 4/1/1; retained OTel 1/1 and Tracee 4/4 stay recorded.
Full make check started 2026-12-07T13:13:00.902786+00:00 at 1c349ab1b568136ece86741ac2229aec79209e73, taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Running stage PID: 1572310. Expected completion: 13:30–13:45Z (estimate); no completed result recorded for this new check.
Expected outputs: /workspaces/kprog-raw/formal270/check-status.json and /workspaces/kprog-raw/formal270/check-build.log.
Blockers: prior first failure corrected; completion of the new full check is outstanding.
Exact next step: Read /workspaces/kprog-raw/formal270/check-status.json once after PID 1572310 exits and summarize check-build.log with coordinator/tools/vlog.py. Preserve and commit the completed log and status. If make check passes, record success with Cilium 571/4798 and O1/O2/O4 4/1/1. Otherwise record the first failed file/line, then continue formal dependencies while preserving every theorem name.
