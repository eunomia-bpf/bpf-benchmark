Candidate 3184d72322 Share block-boundary frame reaching definitions (unlanded in xframe81;86 production additions/16 deletions,14 test additions, 2 freeze-open rows).
50 focused tests pass. 288,000 direct reaching queries and 1,000 complete CFG reconstructions match12eece1317 exactly.
Indexed measurement ended exit124 after780s; bounded traces locate repeated predecessor walks. Candidate shares lazy component summaries per byte lane and releases cell caches.
Candidate reconstruction completed: 33 lifetimes in 25 cells; cell 277 uses root 243+224 at 28 reloads. Storage reuse/layout remain running.
Retained peak:95 cells, 59 full/36 low halves, 616 byte lanes; bb195123 index170, cell308 reload. Prior frame 792 B, rounded chain 800 B. All cells named in instruction-evidence.json.
Tetragon named 0/33 ->0/33; application 68/116 ->68/116.
Tracee named 0/19 ->0/19; application 132/165 ->132/165.
New comparisons/claims/loads/verdicts/landings:0/0/0/0/0.
Measurement PID372656, limit near 03:03 UTC; /workspaces/kprog-raw/xframe83/final/measure.exit, measurement.json, rematerialization.json, peak.json.
Generation PID373483, limit near 04:31 UTC; /workspaces/kprog-raw/xframe83/generation2.exit, bsame.log, generated-measurement.json; source 3184d72322, worktree task xframe81.
Earlier generation PIDs 299682 (bb86134342, limit 04:22 UTC) and 266637 (limit 03:54 UTC) still run. Worktree deadline 05:14 UTC.
Exact next: read candidate measurement and name its new peak cells; reconstruct the next measured lifetime if chain > 512. On timeout use final/measure.log active phase. Consume generated comparisons, use latest retained B, and claim/load only changed B with chain <= 512; add its verdict. Land xframe81 on named gains; otherwise save/drop before TTL.
Blockers: final layout/full-B comparison in progress, retained chain 800 B. One launcher attempt ended before compilation with wrong path, preserved separately; corrected attempt is running.
