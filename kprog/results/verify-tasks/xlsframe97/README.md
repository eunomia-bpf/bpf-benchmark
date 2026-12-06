# Recovered byte-copy iterator frame

Candidate commits: 73e8f7449c restores d724e528c4 private-spill identity and counted native word copies; f47f805798 inlines the unchanged byte-copy iterator. Neither has landed.
Named request: Tracee post-LSEu4v. Before/after on landed source: 0/1 accepted. x86 census baseline: 299/385. No new verdict yet.
The predecessor B at d724e528c4 remains refused at B300471 / P0x46a2, processed 1442602. BTF maps to its native word store; inferred address interval is recorded in retained xlsframe96 log. Frames: caller 504 B plus helper 9 B, rounded chain 544 B.
Checks: 99,459 inline/separate differential cases pass for destination bytes, return value, helper order, recovered faults, and early iterator exhaustion.
Background pipeline PID 289753; generation PID 289754, started 2026-12-06T19:51:17Z. Generation historically took 898 seconds; expected finish about 20:07Z, followed by frame check, bsame comparison, indexed first load if chain <=512 B, and land on acceptance or save/drop otherwise. Pipeline writes /workspaces/kprog-raw/xlsframe97/pipeline-status.json, frames.log, summary.log and result.md; it updates the coordinator result.md and commits its final receipt.
Exact next step: Read pipeline-status.json and frames.log after generation. A rounded chain above 512 B stops before loading; reduce caller slot demand next. A smaller chain proceeds through comparison and the first indexed load. Retain all prior verdicts.
Blocker: full generation pending; no acceptance gain recorded. No prior B reloaded. Raw output: /workspaces/kprog-raw/xlsframe97.
