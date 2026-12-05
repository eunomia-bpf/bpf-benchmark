Candidate ef7be7eefb6e2914b5ed60a227d5c01c63eab003 is committed in /var/tmp/kprog-worktrees/kprog-agenerr13 and is not landed.
Baseline: d5a1d62a9f, Tracee cohort accepted 0/3, refused 3/3; all at B281 after 253 processed instructions. Candidate verdicts: pending 3/3.
Production change: arm64_sim_local_bpf.h, bpf_task_pt_regs uses ARM64_SIM_L_HELPER_POINTER_RESULT instead of ARM64_SIM_L_HELPER_SCALAR_RESULT (+1/-1); one freeze row. Commit hook and diff whitespace check passed.

Running: generation 736338, pipeline 736992, server 736991; Spark worker Python PIDs 1603060 (spark1), 1414158 (spark2). Estimated output availability 2026-12-05 10:45 UTC. Outputs stay under /workspaces/kprog-raw/agenerr16/; Spark workers upload result archives there. Candidate source/verification commit is ef7be7eefb6e2914b5ed60a227d5c01c63eab003.

Exact next step:
1. Read /workspaces/kprog-raw/agenerr16/pipeline.done, records.json and pipeline.log. If still running, preserve those processes; this session ends under the no-wait rule.
2. If result archives exist but collection did not finish, run python3 /workspaces/kprog-raw/agenerr16/driver.py --collect < /dev/null. Do not load the objects again.
3. Summarize logs with coordinator/tools/vlog.py. If the named cohort gains, run bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land agenerr13; this lands the retained worktree commits including ef7be7eefb6e2914b5ed60a227d5c01c63eab003. Record actual landed hashes and commit the updated receipt through csub/commit.sh.
4. If still refused, retain each B and verdict in records.json and read only the first refusal's nearby instructions. The next implementation starts at kprog/arm64/arm64_sim_local_bpf.h:1427 and the helper-result macros around 2463 and bpf_task_pt_regs around 2738. Continue only the requests still lacking acceptance; do not reload unchanged B. Land only on gain; otherwise record the cause, and drop agenerr13 only when ending that worktree.

No external blocker. Generation and first verdicts are the remaining dependency. Shared-tree unrelated changes were preserved.
