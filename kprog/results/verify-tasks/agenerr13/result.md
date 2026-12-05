# Result

Candidate 001fd2304b: single-helper scalar-read outlining with inline byte copy.
Unlanded production commit: 6 added / 5 removed production lines and two freeze rows.
Tracee named cohort: retained accepted 0/3 -> 0/3; retained refused 3/3 -> 3/3.
Candidate generation and checker verdicts are pending; no acceptance gain is claimed.

The earlier source-state evidence is retained in
kprog/results/verify-tasks/agenerr12/source-state-evidence.json:
B20503-B20511 map to native traversal 0x41fc-0x4214 and B22503 to 0x45bc.
Dentry/mount equality constraints, buffer offset and string-read outcomes remain
live across traversal iterations. The present candidate measures whether a
single outlined scalar-read subprogram reduces those distinct caller states
within the existing loader layout.

Active jobs at 2026-12-05T09:55:49Z:
- Workspace generation PID 705514, output generate.done/generate.log and candidate/*/gen.json.
- Workspace orchestration PID 707553, output pipeline.done/pipeline.log and records.json.
- Workspace receipt server PID 706320 on port 19413, output server.log.
- Spark1 worker PID 1592796; Spark2 worker PID 1405098.
  Both use /home/yunwei37/kprog-verify/agenerr13/worker.log and worker2.done.
Generation expected around 09:57Z, following the prior three-request generation
of 221-226 seconds. Guest receipts expected around 10:00Z; this is an estimate.
The session ends with jobs retained under COMMON.md's no-wait rule.

Exact next step: inspect pipeline.done, pipeline.log, records.json and the
per-request gen.json files under /workspaces/kprog-raw/agenerr13. If packaged
loads completed, run vlog.py on each returned log and retain instruction evidence
for the new first refusal. If the named requests gain, check git status and land
with wt.sh land agenerr13; otherwise continue from that refusal in this worktree
before its three-hour TTL, or save/drop it. Generation and first-load orchestration
are already active: do not launch another generation or load for the same B.
If pipeline.done is 1, inspect its log and repair only the orchestration fault,
preserving claims and all completed verdicts. Collect returned receipts with
python3 /workspaces/kprog-raw/agenerr13/driver.py --collect only as needed.
Update this receipt with final statuses and the landed commit. Stop only the
task receipt server after both workers upload. Worktree created around 09:47Z,
so land or save/drop before 12:17Z.

Pending dependency: candidate generation and first changed-B load results.
