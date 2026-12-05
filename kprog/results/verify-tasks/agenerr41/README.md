# Tracee arm64 stack-tag update landing

Landed source commit `5393b3f0ca87a4eaea4f085f4f156caa49e936e1` restores candidate `be46032e7401422cca9191fed09a53e72b95a186`, whose worktree was lost in the lab restart. Their stable patch ids are equal. The restored worktree was removed by `wt.sh land agenerr41`, and the landing was pushed to master.

| Application / named cohort | Before accepted | After accepted |
| --- | ---: | ---: |
| Tracee arm64 | 0/3 | 2/3 |

| Request | Indexed candidate verdict | Processed instructions | First refusing instruction |
| --- | --- | ---: | --- |
| post-BYpc61 | accepted | 16,638,757 | none |
| post-JKA8lH | accepted | 16,638,757 | none |
| post-xKDiTz | refused: processing limit | 16,777,217 | B28382 |

All three candidate objects differ from their retained predecessors according to agenerr40's bsame comparisons. Agenerr40 loaded each candidate once on the Sparks and indexed each verdict before this session. This session matched all three verdicts with vindex lookup and collected the completed PVC logs using vlog.py; it generated zero objects and performed zero loads. Evidence names the exact candidate-source commit and verification-tool commit, both be46032e74, alongside the landed restoration commit. Earlier verdicts remain attached to their original objects and commits.

The production change simplifies the active private packed stack-tag update while retaining the saved copy-helper implementation. It follows design.md's faithful target-ISA interpreter specialization followed by ordinary stock-checker analysis. The landed delta is 220 added / 43 deleted production lines in four files plus four freeze-ledger rows. The restored commit passed hooks and diff checking; the per-program verdicts are the retained candidate results above.

Raw completed outputs: `/workspaces/kprog-raw/agenerr40/{records.json,jobs.json,generate.done,collect.done,results/}`. Landing log: `/workspaces/kprog-raw/agenerr41/land.log`. The receipt evidence maps each object, request context and index key to its result. These are named-cohort counts; application-wide counts remain the coordinator census's responsibility.
