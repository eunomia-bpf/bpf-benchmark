# xtetlimit46: retained-bytecode state capture

The retained B at 3f2464af8d for post-13aOPX has an indexed refused verdict at B39262 after 16,777,217 processed instructions. Its frame is 504 bytes, rounded to 512. The 14-request Tetragon group remains 0 accepted and 14 refused. Shared-index lookup reuses the recorded verdict; this task generated no new B and started no ordinary verdict load.

One authorized diagnostic capture started at 2026-12-06T00:33:13Z, using the retained B, recorded map shapes, and the existing kernel. It records checker states without changing the indexed verdict. The runner uses the existing debugfs mount. The analysis counts instruction visits, maps the twelve most visited instructions to generated source and native instructions, and records differing register and frame-slot values from up to 128 distinct sampled states per hotspot. The runner compresses the state log after analysis.

All seven saved candidate commits were restored successfully in the task worktree. No production change landed. The restored commits and saved-worktree path are recorded alongside this receipt. The worktree was saved and removed while the capture continued independently.

The capture driver is PID 175809; its guest is PID 175833. Expected completion is around 00:39Z, estimated from the earlier five-minute capture. Outputs remain under `/workspaces/kprog-raw/xtetlimit46/diagnostic/`: `exit`, `analyze.exit`, `histogram.json`, `summary.json`, `full-state.log.gz`, and `verdicts/`. The diagnostic is still running at handoff; instruction hotspots have no result yet.

Next: read `exit`, `analyze.exit`, and `summary.json`; summarize the diagnostic verdict log with coordinator/tools/vlog.py; commit measured instruction/native mappings and differing values. Restore the saved candidate in a fresh task worktree, reduce the measured state growth while preserving source semantics and the 512-byte frame bound, generate the shared B, compare with bsame.py, claim the changed B and load it once, then land when the named requests gain. Keep the retained verdict attached to its B.
