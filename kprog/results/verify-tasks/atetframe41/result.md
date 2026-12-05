Task complete: the candidate was loaded once per newly reserved representative, both refusals were indexed and their instruction evidence recorded. No production change landed.

Candidate: 1d6e1491c4456a62dfbffff57cb8e38b39b54992, Preserve arm64 scalar tag identity in full-width frame spills (unlanded, saved).
Tetragon: 0/16 before -> 0/16 after; representatives 0/2 -> 0/2. No other applications processed.
post-BZEDvA: refused B537039, processed 17198; post-JJoagQ: refused B535902, processed 17102. Both frames/chains 448 B.

The atetframe40 worktree was saved and removed before TTL; saved directory /workspaces/kprog-raw/worktrees-saved/kprog-atetframe40-20261205T210836Z. No running jobs remain. HTTP server 230332 stopped. Spark worker 1751878 completed. No external blocker.

Exact next step: Trace post-BZEDvA B537039 (invalid function call: CALL -1, with no nearby executable-section relocation) back to the emitted call and source operation; trace post-JJoagQ B535902 (ADD64 R2,R8, map-value pointer arithmetic with an unbounded scalar minimum) back to its scalar definition and interval comparison. Use the saved candidate and instruction-evidence.json; preserve genuine semantic refusals. Fix the measured lowering defect, generate only these still-refused representatives, compare retained B using bsame, and claim/load each different B once. Integrate the external frame stages into frame_allocation only after the representatives gain, compare integrated B with loaded B, then land and process the other fourteen.
