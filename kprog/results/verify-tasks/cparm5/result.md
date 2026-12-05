# Exact next step

Handoff stage: verdict-recorded. Candidate source is 1ca291c356fa27a2844004fca17f649d91081f98, with parent candidate 1ea0aa769d. No production commit has landed. Named Tracee accepted/refused stays 0/1 -> 0/1 pending this B's verdict and landing.

First read /workspaces/kprog-raw/cparm5/pipeline-state.json and pipeline.log. Generation and bsame comparison are complete; B differs, and the rounded chain is 448 bytes (main 360, helper 40). The single changed B is reserved and loading on Spark1. finish.py automatically runs collect.py when /workspaces/kprog-raw/cparm5/cparm5-001-result.tar.gz arrives; collect.py validates archive/member hashes and Image/verify-b identity, then indexes the result. Never repeat its claim or standard load.

Active PIDs: Workspace pipeline 1070353 and upload server 1064578; Spark1 runner 1693696 and guest launch 1695174. Generation PID 1065210 has completed. Expected result around 2026-12-05 16:35 UTC (estimate). Spark1 paths: /home/yunwei37/kprog-verify/cparm5/{runner.log,cparm5-001-guest.log,guest.pid}; inspect with Windows OpenSSH only. Raw result and verdict paths: /workspaces/kprog-raw/cparm5/{cparm5-001-result.tar.gz,results/cparm5-001,verdicts.json}.

Active task worktree: /var/tmp/kprog-worktrees/kprog-cparm5. Preserve it for the load; it was created near 16:19 UTC and has the 3-hour TTL. Complete patch on PVC: /workspaces/kprog-raw/cparm5/candidate.patch. If accepted, inspect the diff, run bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land cparm5, and update the named count to 1/0 with the landed hash. If refused, summarize the new indexed B's log with coordinator/tools/vlog.py, map its first refusal, then wt.sh drop cparm5 and record the saved path. Keep all previous verdicts with their B and source commits. For pipeline-error inspect its traceback and Spark1 state before acting; do not duplicate a load.

Next source files: kprog/verifier_range_shaping.h (bounded fill selection, compact tags) and kprog/formal/c/VerifierLoopShaping.h (global typed helper, mode 2 fill). Prior state evidence: /workspaces/kprog-raw/cparm4/{analysis-summary.json,histogram.json,generated-source.c.gz}. The fill P is 0xd9c, correcting the mapper's preceding comment at 0xd98.

After collection stop only the owned upload server PID 1064578. The Spark runner exits after the scheduled job. Preserve any in-progress guest and its claim.
