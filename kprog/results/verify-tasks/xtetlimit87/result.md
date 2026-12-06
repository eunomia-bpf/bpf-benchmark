xtetlimit87: candidate committed; proof checks passed for both representatives; generation/load pipeline running.

Candidate 8d62330da1 Specialize proved four-lane native result stores (9 production/authorization files; includes fc9fea6e64 restoration; unlanded).
Native P0x1d30: RBX={0,4,8,12}; exact RSP alias -280; 32-bit output slots -216/-212/-208/-204. Both representatives pass four rejected premise mutations and eight byte-equivalence cases. Full comparisons and native result stores remain.
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14; representatives accepted 0/2 -> 0/2. No candidate verdict yet; other applications retain their receipts.

Running PID 791358: /workspaces/kprog-raw/xtetlimit87/run.sh. Expected completion 2026-12-06 09:10-09:20Z. It generates two representatives, bsame-compares against xtetlimit84, checks combined frame<=512, claims and loads each changed reserved B once, indexes results. Generation limit only; guest loads outside it. Output /workspaces/kprog-raw/xtetlimit87/{generation.exit,frames.json,load-results-all.json,load-driver.exit,end.utc}; logs alongside. Active worktree /var/tmp/kprog-worktrees/kprog-xtetlimit87 retained for running generator; land or save/drop within TTL3h.

Exact next step: inspect pipeline exit files; summarize checker logs with vlog.py; record bsame, claims and verdicts. On named gains wt.sh land xtetlimit87, then cover the other twelve. Otherwise save/drop candidate, commit updated verdict receipt. If generation/frame failure, fix its measured cause before loading. No recapture or ordinary reload of retained B. No additional jobs or blockers. Session ends because only the running pipeline remains.
