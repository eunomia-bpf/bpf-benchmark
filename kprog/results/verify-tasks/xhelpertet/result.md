Snapshot: 2026-12-04T08:40:02.520875+00:00
Candidate source: 3f64313f27120fb6f7c35b40254cd8168651d1b2; worktree /var/tmp/kprog-worktrees/kprog-xhelpertet.
Retained Tetragon counts: 0 accepted / 10 refused. Candidate: 0 accepted / 0 refused / 10 pending.
Production candidate is committed and has not landed. The task retains all earlier verdicts.

Next step:
1. Read /workspaces/kprog-raw/xhelpertet/pilot-result.json and remaining-results/post-*.json, plus candidate-gen/*/gen.json. Read active-jobs.json before starting processes; the existing watchers perform comparison, claim, first load and add. Do not start a second watcher or load an already claimed B.
2. For a new refusal summarize its log with coordinator/tools/vlog.py, then inspect only its instruction excerpt. Continue the logical-stack-coordinate fix from kprog/x86/x86_sim_local_bpf.h:1509 and kprog/verifier_range_shaping.h:104. Retained source/helper evidence is in diagnosis.json.
3. When named requests gain and no named acceptance is lost, land with bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land xhelpertet. Otherwise retain the verdicts and drop with wt.sh drop xhelpertet, or continue before the worktree deadline. Never regenerate accepted requests.
4. Before landing or dropping, run snapshot-receipt.py again while the worktree exists. After land/drop, update the recorded outcome and source hash, then commit only this receipt directory with coordinator/csub/commit.sh.

Active jobs: 3837406 (pilot generation), 3842786 (pilot comparison and first-load watcher), 3856744 (remaining generation: two workers), 3857654 (remaining comparison and first-load watcher).
Expected remaining completion: 2026-12-04 10:00-10:50 UTC (estimate). Worktree reaper deadline: 10:55 UTC; coordinate landing or preservation before then.
Blocker: candidate generation and first verdicts are pending. Existing stack-read host check reports the baseline null-pointer error as well.
