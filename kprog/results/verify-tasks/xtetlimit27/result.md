Candidate: 41f1244b9fd57e4e5b2daf551cfaec1743504c20 Keep the scalar U32 stack tag within its packed representation (saved, unlanded).
Tetragon: 0/14 -> 0/14 accepted; one different shared B generated and one indexed first load.
Verdict: refused, processed=16777217, B37190 / P0x2355, stack=512.
Evidence: prior B64851/P0x234d visited 4074 times; 2298 state records, 1487 normalized states; offset intervals, condition data and packed scalar-tag histories differ.
Tests: tag 20 -> 4 mismatch reproduced; tag 12 passes 104 round-trips and three narrow-width restore/exclusion/invalidation cases.
Raw output: /workspaces/kprog-raw/xtetlimit27/; predecessor full capture compressed.
Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit27-20261205T213036Z; task worktree removed.
Background jobs: none.
Exact next step: restore 41f1244b9f; capture this B once with the xlsframe13 runner, map P0x2355 and P0x22a5-P0x2349 states, then reduce measured scalar-condition/offset distinctions while keeping tag and flag semantics. Compare each new B before a first indexed load.
Blocker: processing limit; no named acceptance gain, so no landing.
