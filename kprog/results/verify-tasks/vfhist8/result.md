vfhist8 cause measurement complete; generation and the one-load completion driver are running.
Candidate 4bc7e32712 — Pack direct frame value webs by byte interference (277 production lines, 2 freeze evidence rows); not landed.
Named Tracee post-x5cCW4: 0/1 -> pending. Historical Tracee 75/95, Tetragon 18/38, OTel 6/6, total 99/139 unchanged; no census run.
Independent live peak 505 B = 289 resident + 216 spill, bb.46261 index 15 STD to object 553. Deepest-object live bound 489 B = 289 + 200, bb.28513 index 7 STW32 to object 562, P 0x1204.
7,987 value webs include both private byte objects. A 69-web clique has 508 B; all 2,346 edges checked. Adding 9 conservatively pinned bytes gives 517 B. Current aggregate layout is 528/16 B main/helper, versus retained 576/16 B. Placement order alone cannot fit this graph into 512 B.
Eight targeted checks passed. Fresh candidate storage choices so far: 536/16 and 528/16 B; final choice running.
Generation PID 933172; completion PID 942155. Expected finish 2026-12-07 02:34 UTC. Worktree /var/tmp/kprog-worktrees/kprog-vfhist8; raw /workspaces/kprog-raw/vfhist8/; scratch /var/tmp/kprog-tmp/vfhist8/.
Completion driver compares both retained objects, obeys bsame and vindex claim stops, and loads each new B once outside the generation memory limit. Read completion.json, comparisons.json, guest-001/ and vlog.txt there. No claim or load had started when this receipt was prepared.
Exact next step: after completion, retain the B-specific verdict and commit final records; land with wt.sh land vfhist8 only on a named gain, otherwise save/drop with wt.sh drop vfhist8. Then split a clique member's joined lifetime with equivalent edge copies or rematerialize unchanged values to remove at least 12 B from this aggregate bound, or prove tighter pinned lifetimes. Remove only compiler products after jobs end.
Receipt kprog/results/verify-tasks/vfhist8/README.md. No production change has landed.
