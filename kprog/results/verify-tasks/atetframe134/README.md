Arm64 Tetragon simulator-frame index interval, 2026-12-06T07:48Z

Retained B at bdd55ca9c4 was refused at B16142 after 14,496 processed instructions, with a 488-byte frame. Its existing indexed verdict is retained. Its saved worktree was dropped successfully. This session repeated no claim or load of that B.

The first refusal maps through B debug locations to generated source line 17505 and P0x17f4, `str w22, [sp, #12]`. B15937 stores the known offset 92 in scalar map offset 272. B16141 reloads it as an unconstrained scalar, and B16142 adds it to the simulator-frame map pointer. The preceding generated SP normalization is `-224 + ((sp + 224) & 31)`. Existing frame-address dependency tracking starts at physical frame objects; it did not include the existing simulator-stack global.

The predecessor chain was restored in task worktree atetframe135 on current master. Candidate 35469e8a63 extends that same dependency tracking to the simulator-stack global, preserving its scalar index intervals in physical spill storage. The new regression fails before the change. All 11 focused tests pass after it. The measured lowering layout is 496 bytes. Native values, memory operations and frame calculations stay unchanged.

Generation PID 706205 is running under its own 6 GiB limit on CPUs 8-19. Pipeline PID 706206 compares its B against retained atetframe132 B using bsame.py, then performs a single indexed stock-checker load only for a changed B with a newly reserved claim. Retained and busy claims skip loading. The Spark guest has 16 GiB and runs outside the generation memory limit. Finalizer PID 706207 lands only on acceptance; otherwise it saves and drops the task worktree. Expected finish is about 07:54 UTC; pipeline deadline is about 08:14 UTC. Raw outputs use /workspaces/kprog-raw/atetframe134/ as requested. Worktree creation was about 07:42 UTC; the three-hour TTL ends about 10:42 UTC.

Named landed-source acceptance counts before -> after: Tetragon post-JJoagQ 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. The candidate is not landed at receipt creation. The other fourteen requests follow the named request's landing condition; application totals remain the coordinator census's responsibility.

Exact next step: read pipeline-state.json and worktree-finish.json after the finalizer exits, commit comparison.txt and load-results.json plus the new checker summary, and summarize the first refusal using vlog.py. An accepted landed candidate enables generation of the other fourteen still-refused requests with retained-B comparison and one indexed load per changed B. A refused candidate requires restoring the saved chain ending at 35469e8a63 and tracing its new first refusal. A generation or landing error continues from its recorded state without repeating retained loads. No external blocker is established.

Unlanded candidate commits:
35469e8a63 Retain arm64 simulator frame offset intervals
8179d0e00a Retain arm64 frame tag clear-mask selector facts
b0f2b4a61b Keep arm64 dynamic frame indices in physical spill storage
5778ae1f9b Retain existing full-width tag components through arm64 frame packing
069fe91aea Check observed upper halves remain unchanged during selector promotion
c6e9ee6efb Preserve full-width selector accesses in existing arm64 frame cells
fd771b26ac Retain arm64 tag dependency chain alongside current loop lowering
