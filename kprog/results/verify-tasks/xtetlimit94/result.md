xtetlimit94: diagnostic launched; source mapping complete; continuation needs its output.
Candidate 7b0fec6c070f9ae584f6b3c1e737089d6ad920a8: Reapply measured native cursor and saved-cell lowering (nine files, +1719/-52; not landed).
Tetragon 0/14 -> 0/14; named requests 0/2 -> 0/2. Other applications unchanged, not run.
No generation, bsame comparison, ordinary load or index change; existing refusals remain with e58890358f B.
B37579 / P0x21a0, 16,777,217 processed, frame 504 B. All 2,691 source records matched.
Cursor proof: ten iterations, 40 B maximum per advance, 400 B total, 142 proof states.
Capture PID 82880 (qemu 82905); analysis PID 88356; expected finish about 2026-12-06T11:00Z.
Outputs: /workspaces/kprog-raw/xtetlimit94/diagnostic/{exit,analysis.status,histogram.json,summary.json,visits.json,full-state.log.gz}.
Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit94-20261206T105353Z; removed 10:53:53Z.
Exact next step: inspect the pending diagnostic histogram and scalar alternatives at B37573..37583 and its loop, without another capture; record the measured cause. Restore candidate 7b0fec6c07 in a fresh wt.sh worktree only for a measured semantics-preserving lowering; generate two representatives, bsame against xtetlimit92, claim and first-load changed B once, and land on a named gain before covering the other twelve.
Blocker: diagnostic and analysis are running; no named acceptance gain yet.
