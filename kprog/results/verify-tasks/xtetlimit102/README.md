xtetlimit102: scalar immediate and 32-bit comparison lowering.
Production candidate 4ab8446bf68286a1a5950e43a9122ed93528f1b6 Specialize scalar immediate and 32-bit comparisons during x86 lowering.
Restored 45616ebb33 on current master, then extended scalar comparisons to 32-bit lanes and immediate operands. Numeric cells are used only when every incoming native context proves scalar; widths, subtraction flags, native branches and stack lifetimes are preserved.
Predecessor B at 45616ebb33: post-13aOPX refused at B31146 after 16777217 processed instructions, frame 504 B; post-1O5BCt retains the indexed refusal without another load. Both predecessor representative frames are 504 B.
B31146 maps through its own BTF to P0x1f47 CMP EDI,6. EDI has scalar source type in every recorded native call context. 2621 generated-source BTF line records were aligned during source reconstruction. The instruction evidence and source-type facts are retained.
Checks: 122 actual comparisons selected, 12 other operand forms kept on the general path, three additional supported operand forms selected; 400288 comparisons of all six subtraction flags against hardware, zero differences. The measured P0x1f47 selects (RDI,6,32,immediate).
Tetragon retained landed acceptances: 0/14 -> 0/14. Other applications were not generated or loaded.
Representative candidate results: pending.
Candidate frames: pending.
Disposition: candidate committed in task worktree; land follows a named gain. Predecessor worktree saved and dropped after its completed refusal.
Next: After pipeline PID 224361 exits, read generation.exit, load-driver.exit and load-results-all.json. Summarize every new load with vlog.py without repeating it. On a named gain, generate the other twelve in all-requests.tsv, compare each B with bsame.py, claim and load each changed B once, then land xtetlimit102. Otherwise map the new first refusal through its own BTF, save/drop xtetlimit102, and record the next measured lowering change.
Active pipeline PID 224361; expected finish 2026-12-06T13:05:00Z. Outputs /workspaces/kprog-raw/xtetlimit102/generation.exit, load-driver.exit, load-results-all.json and end.utc. Worktree TTL ends before 2026-12-06T15:50:00Z.
Blockers: none; generation and indexed load results pending.
