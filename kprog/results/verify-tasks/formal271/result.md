Formal-only fix committed and pushed: 694457be3dc665876301647a3b6078451f89fd67 — Preserve input-source namespaces across packaged Clight exports.
Production source changes: 0. Formal recipe changes: 4 added / 3 removed lines. New B generations / loads: 0 / 0.
Prior make check at 1c349ab1b568136ece86741ac2229aec79209e73 exited 2 at 2026-12-07T15:14:50.917316+00:00.
First failure: kprog/formal/KProgFormal/ClightRefinement/X86WidthSign64.lean:11:29, unknown X86_program_profile_bpf.f_x86_width_sign_mask.
Correction: preprocessed input keeps the original C basename, including profile sources whose basename differs from their Lean module name. Every theorem name remains unchanged.
Corrected X86ProgramProfile export exits 0; namespace X86_program_profile_bpf; sign-mask declaration present; 30 parts with byte-exact reconstruction.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and 6 scoped witness hashes: 0 / 0 changes. Scoped O1/O2/O4 remain 4/1/1; retained OTel 1/1 and Tracee 4/4 stay recorded.
Full make check started 2026-12-07T15:19:45.776055+00:00 at 694457be3dc665876301647a3b6078451f89fd67, taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Running stage PID: 1698148. Expected completion: 17:20Z (estimate based on the previous 122-minute check); no completed result recorded for this new check.
Expected outputs: /workspaces/kprog-raw/formal271/check-status.json and /workspaces/kprog-raw/formal271/check-build.log.
Blockers: prior first failure corrected; completion of the new full check is outstanding.
Exact next step: Read /workspaces/kprog-raw/formal271/check-status.json once after PID 1698148 exits and summarize check-build.log with coordinator/tools/vlog.py. Preserve and commit the completed log and status. If make check passes, record success with Cilium 571/4798 and O1/O2/O4 4/1/1. Otherwise record the first failed file/line and continue formal dependencies while preserving every theorem name.
