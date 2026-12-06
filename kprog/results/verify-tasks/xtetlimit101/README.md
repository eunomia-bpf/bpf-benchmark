xtetlimit101: scalar comparison specialization; representative pipeline running.
Production candidate 45616ebb33 Specialize scalar register comparisons during x86 lowering (+1803/-53 across nine files, including saved 2bd1998dc1).
Predecessor 2bd1998dc1: post-13aOPX refused after 16777217 processed instructions, frame 504 B; post-1O5BCt retains the same indexed refusal. First stop B32652 maps directly to P0x1e10, preceded by CMP R12,RCX at P0x1e0d.
Both comparison operands have scalar source type in every native call context. The candidate uses their numeric cells with the existing subtraction flags and native branches; stack registers, mixed contexts and narrow operands retain ordinary lowering.
Checks: 48 actual comparisons selected, 12 other operand forms kept on the general path, 200144 comparisons of all six flags against hardware with zero differences; restored cursor checks pass 20 rejected cases and 106938 advances.
One predecessor diagnostic capture: 527577 captured instruction visits, 2025 distinct indices, 1073741823-byte buffer; B32652 visited 369 times and B33568-B33573 each 2345 times. The indexed verdict stays with the predecessor B. Compressed capture retained under /workspaces/kprog-raw/xtetlimit101/diagnostic/full-state.log.gz.
Tetragon retained landed acceptances: 0/14 -> 0/14. Other applications were not generated or loaded.
Representative candidate results: pending.
Frames: pending.
Disposition: candidate committed in active task worktree; land follows a named gain, otherwise save/drop.
Next: After pipeline PID 210333 exits, read generation.exit, load-driver.exit and load-results-all.json; summarize each new load with vlog.py without loading again. On a named gain, generate the other twelve in all-requests.tsv, then compare/claim/load each changed B once and land. Otherwise map the new first refusal through its own BTF, save/drop the task worktree and record the next measured lowering.
Active pipeline PID 210333; expected finish 2026-12-06T12:55:00Z. Outputs /workspaces/kprog-raw/xtetlimit101/generation.exit, load-driver.exit, load-results-all.json and end.utc. Diagnostic PID 204074 finished. Worktree TTL ends before 2026-12-06T15:32:00Z.
Blockers: none; generation and indexed load results pending.
