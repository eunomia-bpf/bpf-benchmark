# Continuation state

Tetragon before 0 accepted / 14 refused; after 0 accepted / 14 refused pending candidate verdict. Production commits in the task worktree: 608cfcdd8d restores numeric chunks (+22/-2 including one freeze row); 53e7a358da explicitly ends the short final chunk (+4/-4). Neither has landed. First generation at 608cfcdd8d was same B as retained xtetlimit2/gen4; no load ran.

Measured source cause and exact interval are complete in README.md, source-interval.txt and retained-widening.txt. P bounds the fill to 4..16 bytes. The candidate terminates its short final chunk exactly; no source instruction, byte value, byte count, or kernel checker changes.

Generation PID 1083406; expected completion 2026-12-05T16:45:28.981434+00:00 (previous generation 88.8 seconds). Output /workspaces/kprog-raw/xtetlimit4/gen2/, gen2.log, gen2.exit. Task worktree /var/tmp/kprog-worktrees/kprog-xtetlimit4 remains required for the load and landing. Source pin in source2.json.

Exact next step: inspect gen2.exit and gen2/*/gen.json. If load2.pid exists, inspect load2.exit, load2-driver.log, comparison2.txt, claim2.json, verdict2.json, frames2.json and add2.json; never start a second driver. Otherwise run setsid nohup bash /workspaces/kprog-raw/xtetlimit4/load2.sh > /workspaces/kprog-raw/xtetlimit4/load2-driver.log 2>&1 < /dev/null & and record its PID. Driver compares xtetlimit2/gen4 with bsame, stops on same, claims the context, loads once outside the generation limit, and indexes the actual verdict. On gain land with wt.sh land xtetlimit4; otherwise record the measured refusal and drop with wt.sh drop xtetlimit4. Commit the final receipt with csub/commit.sh. Keep all retained logs and verdicts. No background job is interrupted.

Generation completed. Load driver PID 1085321; expected completion within two minutes of 2026-12-05T16:46:01.441032+00:00. Outputs load2-driver.log, load2/, load2.exit.
