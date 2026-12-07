Formal-only correction committed and pushed: 2bb49035d47bc61381e7c01f0cdbcaca2063723c — Align the shift-left site proof with the exported arithmetic call.
Production source changes: 0. Formal proof changes: 3 added / 3 removed lines. New B generations / loads: 0 / 0.
Completed make check at 694457be3dc665876301647a3b6078451f89fd67: exit 2, finished 2026-12-07T15:29:01.543375+00:00.
First failure: kprog/formal/KProgFormal/ClightRefinement/X86ShiftLeftSite.lean:42:4, unsolved goals; the only failed module was X86ShiftLeftSite.
Correction: statement 64 is the exported ALU call through _x86_alu_result followed by the result assignment; statement 61 now names another source statement. Updated all three proof references. All five theorem names and all hypotheses remain unchanged.
Inventory before -> after, proof modules/declarations: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Compared 571 application source hashes and 6 scoped witness hashes: 0 / 0 changes. Scoped O1/O2/O4 remain 4/1/1; retained OTel 1/1 and Tracee 4/4 stay recorded.
Full make check started 2026-12-07T15:33:40.456767+00:00 at 2bb49035d47bc61381e7c01f0cdbcaca2063723c, taskset CPUs 16-19, LEAN_NUM_THREADS=2.
Running stage PID: 1711861. Expected finish: 2026-12-07T15:48:40.456767+00:00 (estimate; predecessor took 9 minutes 16 seconds). Completion is not yet recorded.
Expected outputs: /workspaces/kprog-raw/formal272/check-status.json and /workspaces/kprog-raw/formal272/check-build.log.
Blockers: full check completion is outstanding; no production or bytecode work was required by this formal-only step.
Exact next step: After PID 1711861 exits, read /workspaces/kprog-raw/formal272/check-status.json once and summarize check-build.log with coordinator/tools/vlog.py. Preserve and commit the completed log and status. If make check passes, record success with Cilium 571/4798 and O1/O2/O4 4/1/1. Otherwise record the first failed file/line and continue formal-only corrections with every theorem name preserved.
