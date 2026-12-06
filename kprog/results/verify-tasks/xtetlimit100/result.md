xtetlimit100: fused cursor first-use lowering; validation running.
Production candidate 2bd1998dc1 Fuse the bounded cursor copy with its native low-bit use (+1766/-53 across nine files, including restored cef130f822).
Predecessor cef130f822: both representatives refused with one actual indexed load, processed 16777217, frame 504 B. First stop B31828 maps to P0x1d71. No predecessor B was loaded again.
Prior capture P0x21a4/B37452 records 889 normalized pre-instruction signatures and 74 cursor annotations; after the mask there is one normalized annotation. That capture belongs to its earlier B.
Current lowering recognizes the sole-entry MOV/AND pair, fuses its low-bit result, and retains the native AND's flags, full-width later cursor observations, native comparisons, modulo-2^32 arithmetic and stack lifetimes.
Checks: 20 rejected recognition variants, 106938 advances, 19564 empty iterations, 6710 early exits; exact emitted arithmetic passes 821248 boundary pairs and compiles to eight BPF instruction slots with zero conditional branches.
Tetragon retained landed acceptances: 0/14 -> 0/14. Other applications were not generated or loaded.
Representative results: pending.
Frames: pending generation.
Comparisons: pending generation.
Verdict summaries: pending.
Disposition: pipeline lands on a named gain, otherwise saves and drops the task worktree.
Next: After pipeline PID 191956 exits, read finalization.json and the completed receipt. Read finalization.json, load-results-all.json and the representative vlog summaries. If refused, map the new first-stop B to P and measure the cursor signatures for that B before choosing the next lowering; restore saved candidate 2bd1998dc1 only as the starting source for that bounded change.
Active pipeline PID 191956; expected finish 2026-12-06T12:51:49.950456+00:00. Raw output /workspaces/kprog-raw/xtetlimit100/; generation.exit, load-driver.exit, finalization.json and finalization.exit record completion. Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit100; created 2026-12-06T12:19:00Z, expires within three hours.
Blockers: no named acceptance recorded for this candidate yet.
