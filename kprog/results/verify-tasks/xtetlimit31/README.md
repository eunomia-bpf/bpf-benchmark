# x86 loop-state diagnostic

Tetragon named cohort: 0/14 accepted before and 0/14 after. Request post-13aOPX represents the shared B. Other applications are outside scope. No production change landed and no new B was generated.

Candidate B at 3555516932 retains its indexed refusal: B27992/P0x1866, 12,691,153 processed instructions and a sequence of 65,537 jumps. lookup.json preserves the retained record. This task performed zero ordinary loads.

The one permitted diagnostic capture started at 2026-12-05T22:01:08Z, PID 300879, on CPUs 8-11 with a 16 GB guest outside the generation memory limit. run.sh uses the established state_log.c capture and checks whether debugfs is already mounted. It writes /workspaces/kprog-raw/xtetlimit31/diagnostic/full-state.log, then histogram.json, analyze.log, analyze.exit and compresses the full log after successful analysis. Expected completion is within approximately ten minutes of start. At receipt creation the capture is running; this receipt contains no histogram result.

loop-source-evidence.json records P0x181a initializing the 32-bit loop counter to 99,999, P0x1875 decrementing it, P0x1878 materializing the unsigned borrow, and P0x1889 returning to P0x1822. The loop also contains map-helper results and pointer comparisons. These are source observations; dynamic state counts remain to be measured. The BTF mapping check identifies P0x1866 and P0x1875. P0x23d3 has no separate BTF instruction because its comparison is folded into P0x23d6. analyze.py records per-instruction visits and sampled states at these offsets and P0x22a5-P0x2349.

The four predecessor commits were restored in the authorized task worktree. No measured lowering change was made before the capture completes. The restored candidates were saved at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit31-20261205T220237Z and the worktree was removed. No generation scratch was created.

Exact next step: after PID 300879 completes, check diagnostic/exit and analyze.exit, summarize the diagnostic verdict with vlog.py, inspect histogram.json at P0x1866/P0x1875 and P0x22a5-P0x2349, and record the measured cause with instruction evidence. If that evidence calls for a faithful lowering change, restore the four saved candidates in a fresh task worktree, preserve P0x23d3/P0x23d6 comparisons, implement the measured change, generate the shared B, compare with bsame.py, claim and load a changed reserved B once, and land only on a named acceptance gain.

Blocker: the diagnostic capture has not yet completed. There is no new production result or acceptance gain in this session.
