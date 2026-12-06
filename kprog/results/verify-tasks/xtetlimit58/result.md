Production landed: none. Candidate retained: 21fa46ce4a Canonicalize dead upper byte lanes during x86 specialization.
Tetragon named group accepted 0/14 -> 0/14; refused 14/14 -> 14/14. Zero generated B, zero ordinary loads.
Retained refusal: 16,777,217 processed at B38037/P0x2361; frame 504 B rounded 512 B.
Static source evidence: selector P0x21b0/P0x235d, four Boolean stack slots and flag-producing comparisons feeding P0x234d–P0x2359; all 32 source addresses checked against retained proof P.
Permitted diagnostic capture: /workspaces/kprog-raw/xtetlimit58/diagnostic2; analysis complete False; PID 388320; expected finish 2026-12-06T03:20:00Z (estimate); histogram /workspaces/kprog-raw/xtetlimit58/diagnostic2/histogram.json; full-state log compressed after analysis.
First attempt exited before loading because /var/tmp worktree was absent in guest; second invocation uses guest-visible shared verification source at 9d49b56ef7de833fdea01f3f9b932f60a93c1308.
Worktree stack restored, matched saved candidate, saved and removed. No production change without measured evidence. Receipt: /workspaces/repository/kprog/results/verify-tasks/xtetlimit58.
Exact next step: Read diagnostic2/histogram.json and its target B38000–B38060 states; identify the measured interval/tag joins and the hottest B/P source. Use a fresh task worktree to implement a source-semantics-preserving lowering change there; preserve the 512-byte combined frame, generate the shared refused request once, compare with bsame.py and load only a different unindexed B after claim exit 1. The indexed B already has its permitted diagnostic capture; use its retained histogram and do not capture it again.
Blocker: no named acceptance gain; diagnostic job still running; continuation reads its outputs.
