# Next step

Snapshot 2026-12-04T06:39:17.402525+00:00. Resume the committed candidate `a3195240865e76956cdeb0dddf8815ef364d6765` in `/var/tmp/kprog-worktrees/kprog-xframe`; use `wt.sh` task name `xframe`. The shared master snapshot is `9deebad0bb5590191edcb785e1fe00604559d418`; both production paths have concurrent changes there. Preserve the candidate source identity while its existing generation is active. No candidate acceptance gain has been established. Do not land it on the current incomplete records.

Start with `/workspaces/kprog-raw/xframe23/refresh.log`, `tracee-generation.log`, `load-watch.log`, `accepted24.log`, and `source-witness24/`. The active requests at this snapshot are post-6yvtCV and post-ZxiWE9. `gen.py` retains source-transition attempts and then generates at the current commit. Keep their source identities separate. The existing controller compares generated B with retained B using bsame and uses shared verdict-index claims for first loads.

The 14 accepted controls are handled by the already-running `accepted24.py`, after `tracee-generation.exit`. Its outputs are `accepted24/decisions/` and `accepted24/summary.json`. The controls are part of the named cohort and must retain acceptance on the candidate before landing.

The six added requests have not entered the running predecessor queue. Their exact source rows are `/workspaces/kprog-raw/xframe24/extra-requests.tsv`; all 66 are in `all-requests.tsv`. Their before-verdicts are in `extra-baseline.json`, from `kprog/results/verify-tasks/xframetr/frame-causes.tsv`. After a generation slot becomes available, start in the task worktree with `taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xframe24/extra-requests.tsv /workspaces/kprog-raw/xframe24/extra-gen /var/tmp/kprog-tmp/xframe25-extra 1 < /dev/null`, using the existing task memory and process allocation. Compare their new B with the named retained objects; reuse the retained verdict for equal B, and use vindex claim/add plus the stock per-program guest loader for each changed B's first verdict. Keep their logs on `/workspaces`. Do not start a second accepted-control job.

Refresh the receipt using `/workspaces/kprog-raw/xframe24/snapshot25.py` followed by `write-notes25.py`; the snapshot directory is `receipt25/`. Continue generation and first loads through all named requests, recording each next first error. Land with `wt.sh land xframe` only after a gain with no named accepted loss; otherwise retain the verdicts and candidate patch and use the task's drop path.

Active roots and helpers at this snapshot:
- refresh.pid: PID 3534143; 3534143 3534143 Ss    3436    01:49:12 bash /workspaces/kprog-raw/xframe23/refresh.sh
- tracee-generation.pid: PID 3548538; 3548538 3548538 Ss    3556    01:40:03 bash /workspaces/kprog-raw/xframe23/generate-tracee.sh
- load-watch.pid: PID 3555301; 3555301 3555301 Ss   12632    01:37:00 python3 /workspaces/kprog-raw/xframe23/load-watch.py
- accepted24.pid: PID 3639541; 3639541 3639541 Ss   17676       46:44 python3 /workspaces/kprog-raw/xframe23/accepted24.py
- reuse24.pid: PID 3649656; 3649656 3649656 Ss   79212       41:51 python3 /workspaces/kprog-raw/xframe23/reuse-generated24.py
- source-witness24.pid: PID 3624864; 3624864 3624864 Ss   40488       55:04 python3 /workspaces/kprog-raw/xframe23/source-witness24.py

The worktree was created 2026-12-04T04:48:17Z. Its three-hour deadline is 07:48:17Z. Preserve active work while coordinating its lifecycle before that deadline. Expected active-request completion window: 06:55-07:25Z, estimated from the currently observed compiler stages. The remaining cohort and controls have no measured completion time; the predecessor estimated the full queue at 07:00-08:30Z, which extends beyond the deadline. Check live PIDs and exit files before resuming. The two current compiler workers are progressing; no credential or transport blocker is present.
