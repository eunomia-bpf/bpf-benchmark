Production candidates (unlanded):
808dd6e91e Open counted-loop specialization paths for source-invariant preservation.
508187000c Restore scalar U32 stack tag candidate.
aeccad7b35 Restore scalar zero-flag materialization candidate.
56818c84ee Restore pointer-width comparison candidate.
17b769cc3b Restore address-comparison condition materialization candidate.
5d05bacbc0 Lower native decrement-borrow loops with numeric induction (89 production lines).
827d340a22 Recognize prepared map lookup calls (2 added, 1 removed production lines).
Tetragon named cohort: 0/14 -> 0/14 accepted so far; other applications outside scope.
Checks: production parser and render select P0x1822 and P0x19b4; 9 exclusions; native SUB/SETB checks 100035 states; syntax compilation passes. Both loop bounds are 100000 iterations. Original map effects, pointer comparisons and exit flags stay in order.
First generated B at 5d05bacbc0 was bsame same as retained B; zero loads and no new verdict.
Current pipeline PID 31659 runs generation then comparison/index claim/one load in /workspaces/kprog-raw/xtetlimit33/iter/. Expected finish 2026-12-05T22:36Z. Candidate worktree /var/tmp/kprog-worktrees/kprog-xtetlimit33 stays in use; TTL ends by 2026-12-06T01:24Z.
Exact next step: inspect iter/gen.exit, comparison.txt, claim.json, load.exit and verdict.json; summarize any actual log with vlog.py. Do not regenerate or reload the current B. On named gain land xtetlimit33; otherwise record the verdict and instruction mapping and wt.sh drop xtetlimit33. Copy the completed run receipts, clean remaining scratch after the pipeline ends, commit the receipt and update result.md.
Blocker: the changed-B pipeline is still running; no new verdict yet. No timing or paper work.

Generation at 827d340a22 completed. bsame.py reports different; vindex claim is reserved (exit 1), key 0f20a6182a0d6ec19b81a415d54d9e52d097535cf758da7d851ca1f1c68b52c0. The one guest load is running. Static B frame inspection reports main 520 bytes and helper zero bytes. No terminal verifier verdict has been recorded yet.
