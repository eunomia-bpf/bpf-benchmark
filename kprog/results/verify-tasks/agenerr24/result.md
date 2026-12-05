# Next step

Both candidate rounds have durable indexed verdicts in records-round1.json and records-round2.json. Tracee named cohort: 0 accepted / 3 refused before and after. No production change landed; task worktree agenerr24 retains 559e2b68ac and e9690d3078. All six candidate objects have their single recorded verdicts. The round-one and round-two load servers stopped after indexing.

One permitted processing-limit capture for e9690d3078 is running on Spark1, worker PID 1640491, /home/yunwei37/kprog-verify/agenerr26/. Workspace raw output is /workspaces/kprog-raw/agenerr24/diagnostic26/. processes.json records server and postprocessor PIDs and expected finish near 2026-12-05T13:05:39Z. This session ends at the no-wait boundary. The postprocessor writes instruction-evidence.json and analysis.done, then stops the transfer server automatically. B24998 maps to P 0x285c; the histogram determines the next measured loop.

1. Read diagnostic26/analysis.done, postprocess.log and instruction-evidence.json. If the output is absent, inspect Spark1 worker.log and guest.pid; preserve the running capture. No new diagnostic load is required. The raw full-state log is diagnostic evidence next to the indexed verdict, and does not replace it.
2. Review diagnostic26/histogram.json and source-map.json. Start the next loop change from /var/tmp/kprog-worktrees/kprog-agenerr24/kprog/verifier_shaping.py and kprog/arm64/trusted_specializer.py. Source mapping input is /var/tmp/kprog-tmp/agenerr26/post-BYpc61.c; mapping scripts and diagnostic source are retained in diagnostic26/.
3. Preserve native register, flags, ordered reads and exits. Add the required freeze-open row before a production edit. Commit in task worktree agenerr24; generate only these three still-refused requests, compare with round2/records.json via bsame.py, claim each changed B, load it once outside the generation memory limit and index its result.
4. Land via wt.sh land agenerr24 only when named requests gain; otherwise retain the measured evidence and drop/save the candidate. Worktree deadline is 2026-12-05T15:21Z. Commit the final diagnostic receipt with csub/commit.sh using individual paths.

Recovery patch and commit list: /workspaces/kprog-raw/agenerr24/diagnostic26/candidate-recovery.patch and candidate-commits.txt. No generation or normal per-program load remains running.
