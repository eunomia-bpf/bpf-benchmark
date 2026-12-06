xtetlimit137 completed: both named representatives have retained refusals for changed B.

Saved production commits (not landed):
c9c7f7f2b1 Recover retained 496-byte lowering for measured publication work.
48fdbf2649 Simplify exact packed Boolean lane publication.
Receipt commit: 39da28acfa4b1a0aa3414a28a5eb1e1911911f2e Record measured Tetragon publication candidate and indexed refusals.

The completed xtetlimit136 comparison shows the last round reduced visits in P0x2100 by 569,851, P0x1d00 by 343,506 and P0x1f40 by 194,383. P0x1d00 remains the leading mapped group at 1,942,466 visits; P0x20c0 has 1,768,512. Unmapped records retain 4,174,836 visits without native attribution.

The existing proved Boolean-lane publication now uses clear-and-insert assignment. Guards pass: 128 exhaustive lane assignments, 14 CFG guards, 500 CFG model cases, 2,048 representation comparisons, native rendering checks. Both requests generated at 48fdbf2649 with empty source diffs: post-13aOPX 102.7 s, post-1O5BCt 100.6 s. Frame 496 -> 496 bytes; instruction slots 55,205 -> 55,204. Both compare different from their retained d295d49346 B.

One reserved claim permits one load of post-13aOPX outside the generation memory limit. Refused: processed 16,777,217, first refusal B22589, frame 496 bytes. Exact source mapping places B22589 at native P0x20c6, MOV R8,QWORD PTR [RSP+0x38], in saved-value/tag recovery. The durable index keeps that verdict. post-1O5BCt receives a retained claim and reuses it with zero loads. Previous B and verdicts stay recorded.

Counts: Tetragon retained landed acceptances 0/14 -> 0/14; named representatives 0/2 -> 0/2. BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0 named requests. No named gain; no generation of the other twelve and no production landing.

Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit137-20261206T234821Z. Compiler scratch removed. Raw output: /workspaces/kprog-raw/xtetlimit137/. Background jobs: none.

Exact next step: collect one full-run diagnostic for the changed 48fdbf2649 B alongside its existing indexed refusal, using the working x86 counter capture. Compare complete regions with xtetlimit136, including exact P0x20c6 recovery attribution. Do not repeat an ordinary verdict load. Restore c9c7f7f2b1 + 48fdbf2649 through wt.sh in a fresh worktree, change the measured leading group while preserving native recovery and the <=512-byte frame, and regenerate only the two still-refused representatives. Compare with this retained B and load only different reserved B once. A named gain enables the other twelve and landing.

Blocker: the changed B remains refused at the processing limit. No external blocker.
