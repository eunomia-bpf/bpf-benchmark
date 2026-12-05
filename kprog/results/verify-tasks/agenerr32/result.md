# Next step

Collect the running candidate at fe185caade. Start with /workspaces/kprog-raw/agenerr32/{run.json,generate.done,package.log,collect.log,records.json} and the worktree /var/tmp/kprog-worktrees/kprog-agenerr32. The generation/package/collection/server PIDs, Spark worker PIDs and estimated finish time are in run.json. No session is waiting for these jobs.

1. If collect.done exists, summarize records.json and each returned log with coordinator/tools/vlog.py. Preserve each retained verdict; do not regenerate or reload the same B.
2. If a stage failed, inspect its named log and current PIDs. Resume that stage using the existing objects and claims. Guest loads run outside the generation memory limit.
3. If the named requests gain, run wt.sh land agenerr32, record landed commit hashes and per-request verdicts, then update this receipt using csub/commit.sh.
4. Otherwise preserve the measured instruction evidence and verdicts, drop the worktree with wt.sh drop agenerr32, and commit the final receipt. The worktree TTL is three hours; finish or drop it before expiry.
5. The specific remaining compiler investigation, if processing-limit refusals remain, starts from the new B and its first refusal; the prior hot low-slot masked update was removed by the candidate. A new diagnostic requires the recorded candidate verdict first.

The new production change has +3/-1 lines in kprog/verifier_range_shaping.h; the freeze evidence has +1 line. The tag invariant check passed 365,968 cases. Tracee retained acceptance count before: 0/3. New acceptance count at handoff: 0/3; loads pending.
