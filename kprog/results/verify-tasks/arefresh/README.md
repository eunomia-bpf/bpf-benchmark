# Arm64 range and frame refresh

Source commit: 06578a7a1207397185d43eee80da6017b4dc69fd. Verification-tool commit: 508fd438b146880fc4b7de0b44b8087745cb7257. Snapshot: 2026-12-04T13:41:23.802657+00:00.

The two cohorts contain 58 unique requests. 10 accepted requests retained their verdicts with zero generation and zero load. The remaining 48 requests are generated at the pinned source commit.

| Cohort | Application | Before | After | Pending |
| --- | --- | --- | --- | --- |
| arange | tetragon | 0/31 | 0/31 | 26 |
| arange | tracee | 3/13 | 3/13 | 10 |
| aframe | tetragon | 0/33 | 0/33 | 28 |
| aframe | tracee | 10/25 | 10/25 | 15 |
| union | tetragon | 0/33 | 0/33 | 28 |
| union | tracee | 10/25 | 10/25 | 15 |

This snapshot records 2 first loads of changed B and 3 index reuses. programs.tsv binds each scoped request to source, B, comparison, verdict and first refusal; first-refusal-groups.tsv groups the remaining outcomes. Raw artifacts and active logs are retained at /workspaces/kprog-raw/arefresh/. Evidence includes generation records, request contexts, stock-checker logs and Spark identities.

Production changes: zero. Timing runs: zero. A semantic refusal is recorded as refused.

Generation and first loads continue in the background. result.md records process identities and the next collection step.
