Production commits (candidate, not landed):
- eaa80d45be Restore full-count lowering for frame-state diagnosis (1364 additions, 39 deletions including freeze rows).
- e99ec2efc7 Keep aligned partial scalar stores in a narrow cache entry (15 production additions, 2 deletions; one freeze row).
Tetragon retained accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
One diagnostic: 845833 retained state records, 16777217 processed. B35105 R1/R2 constants; B35100/fp-96 holds two interval classes [0,1] and [2^32,2^32+1]. Direct native store P0x227b; upper Boolean P0x22c2. See measured-classes.json and proof.md.
Validation: 164224 arithmetic/read cases and 12288 actual cache-macro cases passed.
post-13aOPX generated different B: 69168 slots, 504-byte frame. Claim reserved; its first load is running. post-1O5BCt is generating.
Pending PIDs: generation 658141; load driver 661040. Expected finish by 2026-12-06T07:15Z. Outputs: /workspaces/kprog-raw/xtetlimit75/generation.exit and load-results-post-13aOPX.json.
Exact next step: consume those outputs, record the indexed first verdict, frame-check and bsame the second representative, then run load_once.py post-1O5BCt once under the claim protocol. Land on a named acceptance gain, then cover the other twelve; otherwise record the new measured stop and save/drop.
Worktree: /var/tmp/kprog-worktrees/kprog-xtetlimit75; created about 06:58Z, TTL deadline 09:58Z. Keep it while these jobs read source; land or drop when their results are consumed. No further capture or ordinary reload of the retained e9d4d65fb2 B.
Raw output: /workspaces/kprog-raw/xtetlimit75/. No new verdict yet; prior processing-limit refusal remains the blocker to landing. Session ends because only the running jobs remain.
