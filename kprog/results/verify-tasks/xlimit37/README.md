# xlimit37: diagnostic capture for the loop-exit copy-count candidate

Tracee named cohort post-g3rXmG: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Other applications: zero generation and zero loads. Application totals remain with the coordinator census.

Created the task worktree at master 6accddc93f2491f3c4bf3927a918fb090bc34434 and restored the production delta from candidate 28d135e874077548f51f7a16e71f23a404afb384. The two-file restoration is +29/-14 and passes git diff --check. No new production implementation or production commit was made. The restored patch was saved at /workspaces/kprog-raw/worktrees-saved/kprog-xlimit37-20261205T153215Z; the worktree was removed.

Started the first diagnostic capture of the retained xlimit36 object with the xlsframe13 state_log.c implementation and xlimit35 driver adaptation, with no debugfs mount. The runner uses CPUs 8-11, a 16G guest, and unlimited virtual memory. The shared index lookup retains xlimit36's refusal; this session performed zero generation, zero standard loads, and zero index claims. The retained verdict is 16,777,217 processed at B143027, with rounded call-chain frames totaling 480 bytes.

The capture is in progress. Driver PID 1003372 and vng PID 1003376 were observed running. Estimated finish 2026-12-05T15:37:00Z, based on the prior capture's 288-second duration plus startup margin. Raw paths, source identity, object hash and retained verdict key are in capture-identity.json. The runner analyzes its log and gzips logs over 100 MB after creating histogram.json. No measured hotspot or new verdict is claimed in this receipt.

Design scope: design.md describes specializing a faithful interpreter and submitting its bytecode to the standard checker. The restored candidate and the next reduction keep source semantics and the 512-byte rounded call-chain bound. Freeze-open rows with measured evidence precede any new production commit. See result.md for the exact continuation.
