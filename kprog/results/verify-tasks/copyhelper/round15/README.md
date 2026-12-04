# Copy lowering continuation, round 15

Snapshot 2026-12-04T09:07:31.132823+00:00. Candidate source 5b5e1ac7e0678b4de6655cfbf2f6a05e83358e2a. Candidate landed on master: True. Landed commit: d3303002238d3efb8dd036de75bb94ad12a8f068. This continuation made no production change. It generated still-refused arm64 post-tOqwks at the candidate commit; bsame.py compared it same with the already reserved round11 object, and the index deferred another load. active-object-comparison.txt and post-tOqwks-comparison.json retain that evidence. It collected first-load results from the existing round11 and round12 drivers, compared generated objects through their existing bsame.py comparisons, and reused indexed verdicts without repeat loads.

| Architecture | Application | Named requests | Accepted before | Retained plus candidate accepted | Candidate accepted | Candidate refused | Pending |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| arm64 | tetragon | 2 | 0 | 0 | 0 | 2 | 0 |
| arm64 | tracee | 28 | 4 | 6 | 2 | 22 | 0 |
| x86 | tetragon | 2 | 0 | 0 | 0 | 2 | 0 |
| x86 | tracee | 8 | 2 | 6 | 6 | 2 | 0 |

These are named-cohort counts. Application-wide totals remain with the coordinator census. Candidate acceptances become master counts after landing. Historical acceptances retain their object-specific verdicts.

The candidate changes kprog/formal/c/VerifierLoopShaping.h by 8 added and 3 removed production lines. Its prior semantic fixture recorded 37,986 passed comparisons against sequential recovered-byte behavior, covering both ISA primitives. This continuation reuses that record. The x86 Tracee gains are post-dn41Tr, post-rgPk8n, post-2m5FnS and post-FThtYp. Existing x86 and arm64 acceptances were retained.

programs.tsv records the actual generation commit, object, context, comparison and verdict log for every request. Round11 post-tOqwks was generated at 4ba480d189; round12 objects use 5b5e1ac7e0678b4de6655cfbf2f6a05e83358e2a. Verification-tool commit for the x86 cohort: 508fd438b146880fc4b7de0b44b8087745cb7257. Arm64 verification identities stay with round11/arm64-identity.json and round12/cohort-identity.json. Raw records are under /workspaces/kprog-raw/copyhelper6/ and /workspaces/kprog-raw/copyhelper15/.

instruction-evidence.txt contains per-log summaries and bounded instruction context. A processed-instruction limit records resource exhaustion; it does not establish a semantic defect in P. Stack-frame refusals remain recorded against their generated B. No performance run occurred.
