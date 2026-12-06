Unlanded production candidates:
84820b5159 Restore full-count lowering for frame-state diagnosis (restored 496285097b).
97048f0ab9 Keep aligned partial scalar stores in a narrow cache entry (restored 7a78381bc4).
acb5976198 Materialize narrow scalar zero flags with bounded subtraction (restored 3f9e5f2f82).
1a5b59df06 Materialize Boolean fold mode with a narrow zero flag (restored fe349d6a9c).
35345fb575 Initialize Boolean folds on the native mode paths (8 insertions, 3 deletions; includes evidence rows).
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14 on retained landed source. No other application generated or loaded.
Measured cause: at fe349d6a9c, B36862..36867 zero-flag arithmetic after the native mode branch has an interval on its unequal path and a constant on its equality path. B36864 [0,1]/1 becomes B36867 {0,2}/2, with 321/290 annotations. The new candidate resets at P0x21d7 and seeds two at P0x21dd on the existing P0x21db equality path. Source syntax and generated initializer placement checks passed.
Pipeline PID 707342, start 2026-12-06T07:49:08Z, expected finish approximately 08:00Z. Outputs /workspaces/kprog-raw/xtetlimit80/{generation.exit,load-driver.exit,frames.json,load-results-all.json,*-comparison.txt,*-claim.json,verify-identity.json,load-*/}. No new candidate verdict asserted while pending.
Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit80 remains for the running job; expires 2026-12-06T10:47:18Z. Scratch /var/tmp/kprog-tmp/xtetlimit80 remains until mapping is done.
Exact next step: consume completion records without repeating generation or claims, summarize each new load, inspect frame and comparison records, and land with wt.sh land xtetlimit80 on a named gain. Then cover the other twelve refused requests. Otherwise map the new first stop, record its cause, and save/drop once no job uses the worktree. Blocker: pipeline running; no independent work remains.
