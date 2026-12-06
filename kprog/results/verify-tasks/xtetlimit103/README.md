xtetlimit103: fuse the closed Boolean reduction.
Production candidate 1921bfca6bfb40957b44e4d1f45f6a9a50f42869 Fuse the closed Boolean reduction into its final EAX value.
Predecessor 4ab8446bf6: post-13aOPX refused at B39112 after 16777217 processed instructions, frame 504 B. post-1O5BCt retains its indexed refusal with zero further loads.
The predecessor stop maps through its own BTF line interval B39111..39112 to P0x2351 MOV ECX,[RSP+0x44]. Source reconstruction aligned 2552 generated-source BTF records. This instruction is inside the matched four-lane Boolean reduction.
Restored the saved predecessor candidate on master 578712230d. Reused its closed-lifetime proof: Boolean publications, matched native AND/OR branches, no external entries into the reduction, and RSI/RCX/RDX dead after TEST. Emit folded EAX at the first final load, omit twelve internal reduction instructions, and keep the native stores and final TEST. Native comparisons, modulo-2^32 results and stack lifetimes follow the existing lowering.
Checks: 186 exhaustive Boolean-prefix/mode cases, four zero-fill states, four negative recognizer cases, two selected reductions; EAX and final TEST flags match.
Tetragon retained landed acceptances: 0/14 -> 0/14. Other applications were not generated or loaded.
Candidate results: pending generation and indexed first-load processing.
Candidate frames: pending generation.
Disposition: production candidate committed in xtetlimit103 worktree; land follows a named gain. xtetlimit102 saved and dropped after its completed refusal.
Next: Read generation.exit, load-driver.exit and load-results-all.json after pipeline 236806 exits. Summarize each actual load with vlog.py and retain indexed verdicts without loading again. On a named gain, generate the other twelve still-refused requests in all-requests.tsv, compare each with bsame.py, claim and load each different B once, then land xtetlimit103. Otherwise map the new first refusal through its own BTF and record the next measured lowering change; save/drop the candidate worktree.
Pipeline PID: 236806. Expected finish: 2026-12-06T13:15:00Z. Raw outputs: /workspaces/kprog-raw/xtetlimit103/. Worktree: /var/tmp/kprog-worktrees/kprog-xtetlimit103; TTL ends before 2026-12-06T16:00:00Z, land or drop before 15:30Z.
Generation alone has the 6 GB limit; guest loads run outside it. The driver compares against xtetlimit102 B and stops at same, retained, or busy before loading. Guest-launcher source identities are written in verify-identity.json once generation finishes.
Blockers: none. The active pipeline has the next generation and load steps; continuation starts from its outputs.
