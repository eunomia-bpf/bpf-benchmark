# arm64 census refresh with retained task verdicts

Snapshot 2026-12-03T22:28:48.650998+00:00; master 508fd438b146880fc4b7de0b44b8087745cb7257. Predecessor: kprog/results/verify-census-arm64/20261203T193154Z/. Each request keeps its B source commit and source interval.

All 325 requests with P have a retained verdict: 200 accepted, 125 refused. This session selected 134 older refusals for refresh; 74 identical B reuse their recorded verdict, 57 different B received one load each, and 3 refreshes remain.

| Application | Before | After | 12-02 baseline |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 26/27 | 26/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 6/6 | 6/6 | 4/6 |
| tetragon | 66/114 | 66/114 | 49/114 |
| tracee | 74/154 | 78/154 | 62/154 |
| total | 196/325 | 200/325 | 148/325 |

Against the baseline: 52 refused-to-accepted and 0 accepted-to-refused transitions. transitions.tsv names every request. Every accepted-to-refused request needs an introducing-commit attribution and a separate problem task.

Before a new load, comparisons cover the census B, associated task-result B, and other discovered task generations for that request. An identical B keeps its recorded verdict. A match to a generation without an associated result is held for association. refresh.tsv links task receipts. known.json in evidence.tar.gz retains each comparison input B path, generation identity, verdict log and origin. Extracted original inputs remain under raw acensus23/retained-artifacts/.

verdicts.tsv records each actual verdict and B source commit; refresh.tsv records candidate source intervals separately. Reused task verdicts link their original task receipt for verification-tool identity. Own batches record the verification tree, script last-change commit, verify-b source commit and executable hash in audit.json. Input archive and transferred-file hashes are checked on the Spark. Result hashes, kernel image and guest shutdown records are checked before writing this receipt. vlog-summary.tsv is the first view of newly consumed checker logs.

Generation continues from raw acensus22/ using its existing three-worker process. continue.sh compares completed records and dispatches only changed B. Spark workers use independent directories and two concurrent loads per guest. No production source or timing result changed.

Next: continue generation, comparison and load processes. Start with refresh.tsv, comparisons.json, known-issues.json, continue.log and coordinator/cx/acensus23/result.md. Diagnose saved generation errors and associate held task B before dispatch. Pending refreshes retain their earlier verdicts. This mixed-source census explicitly records each B source and does not assert a common source HEAD.

The cross-request audit found one repeated B load in the initial batch: post-5sOQk2 matches retained post-BvRFVA in both canonical B and loader context. The pre-load comparison covered its own request and missed the other request. Both results remain recorded. Subsequent dispatch uses the full 325-request canonical and loader-context index; cross-load-audit.json retains the repeated-load evidence.
