Candidate 8630d60224 is committed in inherited worktree /var/tmp/kprog-worktrees/kprog-atetframe60; not landed.
901d3db252 — Reconstruct finite spill values along their defining branch paths.
8b924458dc — Check finite spill reconstruction across branches and loops.
8630d60224 — Keep the machine-document terminator outside specialized blocks.
Tetragon representatives 0/2 -> 0/2, two pending; named group 0/16 -> 0/16. Other applications: zero generation and zero loads.
B at 9ceb56e0ce remains refused: post-JJoagQ B224287 / processed 254290; post-BZEDvA B228314 / processed 82514. No repeated load; old server PID 149347 stopped after command-line check.
Measured cause: two-valued tag cells each have 232 definitions and two reads. Single-cell reconstruction leaves frames 560/568 B; batch path reconstruction removes 759/757 cells and reduces intermediate compiled frames to 504/512 B. Focused branch/fallthrough/loop and initialization checks pass; the document-ending check passes.
Next: read /workspaces/kprog-raw/atetframe61/generate.rc, finish.rc, load-results.json; check gen.json source identities. The prepared driver compares with atetframe60 B using bsame.py, claims, and loads only reserved changed B once on Spark1. Inspect verdicts; on a gain run wt.sh land atetframe60 (freeze evidence is committed), then the other fourteen without retained acceptance. Otherwise record new instruction evidence and wt.sh drop atetframe60.
Background: generation parent PID 168476, finish driver PID 168936, HTTP server PID 168935 on port 19561. Expected finish about 00:45Z including source-identity follow-up generation. Outputs /workspaces/kprog-raw/atetframe61/finish.rc and load-results.json. Intermediate measurement PID 169125 completed rc 0. Check command line before stopping server.
Original worktree creation about 23:55Z; land or save/drop by 02:55Z on 2026-12-06. No extra worktree was created. No current infrastructure blocker; final candidate generation/verdicts are pending.
