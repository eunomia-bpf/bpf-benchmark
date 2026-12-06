Production candidates, committed and unlanded:
496285097b Restore full-count lowering for frame-state diagnosis (restores eaa80d45be).
7a78381bc4 Keep aligned partial scalar stores in a narrow cache entry (restores e99ec2efc7).
3f9e5f2f82 Materialize narrow scalar zero flags with bounded subtraction (12 production lines added, 1 removed; 2 freeze-open rows).
Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14 on retained landed source. Candidate verdicts pending.
Measured e99ec2efc7 diagnostic: 846184 annotations; B37639/P0x2250 CMP R13D,5 consumed at P0x2254 SETNE DIL. R3 constant 6: 1051; full unsigned-32-bit: 530. fp-336 carries the same two scalar classes.
Hotspot B39022/P0x2351: 2979 visits; Boolean-fold classes [0,1]:1838, [2,3]:929, constant 2:212. No cache-tag split established by these annotations.
Actual compiled helper passed 165540 semantic checks; generator Python syntax passed.
As of 2026-12-06T07:25:41.598242+00:00, pipeline PID 679960 runs generation followed by indexed loads. Expected finish about 2026-12-06T07:32Z.
Outputs: /workspaces/kprog-raw/xtetlimit77/{generation.exit,generation.log,gen/,load-driver.exit,load-driver.log,load-results-all.json,*-comparison.txt,*-claim.json,verify-identity.json}.
Generation alone has the 6 GB limit; guest loads do not. One generation worker on CPUs 8-19.
Exact next step: consume pipeline outputs; run python3 /workspaces/kprog-raw/xtetlimit77/inspect_frames.py, compare each frame to 512 B, summarize first-load logs with vlog.py, and preserve indexed verdicts with generating commit 3f9e5f2f82. If named requests gain, wt.sh land xtetlimit77 and then cover the twelve remaining refused requests. Otherwise save/drop the candidate worktree and select the next measured lowering change from the new stop.
Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit77 remains for its running job; created about 07:17Z, expires by 10:17Z on 2026-12-06. Land or save/drop before expiry.
Blocker: representative generation and verdicts are pending. No new load count or verdict is asserted.
