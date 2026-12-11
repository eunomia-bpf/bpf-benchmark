AArch64 remains at 277/349 accepted, or 277/326 verifiable. No new completed acceptance was added.

At 46c3df1fa1, reconstruction before storage reuse reduced the filter-argument frame from 584 to 544 bytes. The 544-byte B stays unloaded. Final MIR and frame outputs were compressed under /workspaces/kprog-raw/cxa-frame17/precoalesce-captures/; their completed 172540773 bytes of scratch were removed. The retained before-MIR cache remains in use for the next iteration.

Candidate b9ae5ce8d8 adds optional reconstruction from complete private four-byte cells, preserving zero extension, later arithmetic width, access width and root-write guards. All 83 unit tests passed. One-worker MIR iteration PID 70677 writes /workspaces/kprog-raw/cxa-frame17/word-root-frame.json next. Its input uses four-byte tag-word stride. A whole-program result must identify its actual selected tag layout; this MIR result does not measure the isolated eight-byte-stride layout.

The 14-twin process-event family's retained refusal reached 16777217 processed instructions with a 480-byte frame. Candidate 83380f4024 recovers the isolated-tag/count-loop source and passes all 41 unit tests. Syntactic native-loop analysis recognizes three qword-copy numeric iterators at P0xb9c, P0xd48 and P0x2f2c. This candidate is prepared and not generated. Generation remains serial, with the larger filter-argument family taking priority.

Filter candidate e4c7e79877 remains in its first load, controller PID 53658. Its controller records the actual verdict, lands a named gain while source is present, and harvests exact native/context twins. Its source is saved/dropped at 21:00:07Z if still present; an acceptance after removal requires fresh recovery and landing with retained verdict reuse. Frame and event worktrees have their own TTL timers. Next read the word-frame result, then continue the fitting-frame reduction or first whole-program generation; retain every actual refusal.

The current guest uses 7.0.0-rc2+. Linux 6.19.6 verification remains unperformed. No native program, kernel, paper, x86-only source, or verify-b edit was made.
