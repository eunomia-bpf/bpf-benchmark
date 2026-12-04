# Continuation

Read generation.log and finish-representatives.log; let the existing generation and first-load driver finish. Do not restart them or reserve/load their B again. If all three representatives have durable verdicts, run /workspaces/kprog-raw/xaddrtet/reuse-groups.py to bind each identical-input request to the retained canonical B/context verdict. Inspect refused candidates with coordinator/tools/vlog.py, identify the exact intervening provenance loss, and implement a faithful lowering fix in the existing worktree. Compare each changed B with bsame.py, claim before one load, add its observation, and land a production fix only after the named requests gain. Update this receipt with build-receipt.py and commit.sh. Drop the unchanged worktree with wt.sh only after all jobs finish.

Start from `programs.tsv`, `input-groups.json`, `historical-provenance.json`, the existing worktree, and the raw driver scripts.

Background jobs: [{"pid": 3829108, "name": "generation"}, {"pid": 3844909, "name": "finish-representatives"}]. The larger representatives entered final compilation at about 08:15 UTC. Estimated completion is around 08:35 UTC on 2026-12-04; this is an estimate, and generation has a pre-existing 7,200-second timeout. Keep the worktree available while its jobs run; its creation was about 07:55 UTC and its TTL is three hours.
