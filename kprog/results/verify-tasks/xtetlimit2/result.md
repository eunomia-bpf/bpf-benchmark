# Handoff

Worktree: /var/tmp/kprog-worktrees/kprog-xtetlimit2, created 2026-12-05T16:05Z; three-hour expiry approximately 19:05Z. Current source 39fb259634; preceding candidate commits 79e3eb04bf, 3d3bd6940f, 225f370fda remain in this worktree. Land/drop with task name xtetlimit2.

Generation PID 1066596 (child 1066597), output /workspaces/kprog-raw/xtetlimit2/gen4, log gen4.log, completion marker gen4.exit. Estimated finish approximately 2026-12-05T16:35Z, depending on compilation. No background load has been started.

Exact next step: read gen4.exit and summarize gen4.log. If generation succeeded, run from the task worktree: python3 /workspaces/kprog-raw/xtetlimit2/load4.py < /dev/null, as a detached background job. That driver compares gen3 against gen4 using bsame, stops on unchanged B, writes frames4.json and context4.json, claims through vindex, stops on every claim result except exit 1, runs one guest load outside the generation memory limit, then adds the verdict. Its outputs are comparison4.txt, claim4.json, guest4.log, guest4.exit, load4/, add4.json and verdict4.json. Read frames4.json before treating any acceptance as a named-request gain.

If that B gains, land with wt.sh land xtetlimit2, then update the receipt through csub/commit.sh. If it remains refused, summarize its first refusing instruction using vlog.py and map the bounded cursor to P; preserve each verdict with its own source. A no-gain completed step can be saved with wt.sh drop xtetlimit2. Intermediate products in /var/tmp/kprog-tmp/xtetlimit2 may be removed after generation completes; retained objects and logs stay on /workspaces.
