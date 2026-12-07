atetframe359: numeric stack-release group positions.

State: candidate committed; generation running.

Completed capture from atetframe357 was read; no new diagnostic capture was submitted. The three heaviest captured loop heads are B78985/P0x195c (686 visits), B78699/P0x1950 (680 visits), and B78001/P0x1a60 (5 visits). At each of the first two heads R1 takes ten exact values 8,16,24,32,40,48,56,64,72,80. At the third head R1 has zero and two scalar identities; R2 has three scalar identities with interval 4..4092. Stack fp-168 has three printed forms, fp-176 three scalar identities, and fp-192 five scalar identities with interval 0..0xfff7. Annotation omissions are not reconstructed.

The hot heads belong to helper-clobber stack release. The old lowering carries an eight-byte group cursor around the latch. The candidate reconstructs each exact cursor as clipped_first + 8*numeric_position, with ceil((clipped_end-clipped_first)/8) groups. Clipping, each ordered byte environment read, tag clearing, native registers, exits and NZCV retain their semantics. The native branch of the iterator uses an ordinary for loop.

Production commits: ecdaf2b049 opens the two paths with capture evidence; 77f7336f63 enumerates released stack groups with exact numeric positions. The preceding 17 saved commits from fd22f18c50 were restored onto current master. Design: validation step 2 specializes the faithful interpreter into B for stock checking.

The two existing stack-release tests passed, now compiling and executing both iterator branches. They compare bytes, the complete ordered environment-read sequence and tag results for clipped intervals, arbitrary endpoints and signed wraparound edges. Only post-BZEDvA is generated; CPUs 8-19, one generation process, generation-only 6 GiB limit. Loads use a 16 GiB Spark guest outside that limit. Verification-tool commit: a8a175f07dfddceb184ddb70209e77c37ac75ac2.

Retained B at 0a6b92a808 remains refused: processed 16777217; first refusal B83381/P0x196c; direct frame 488 B; rounded chain 512 B. Every indexed verdict stays with its B.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals belong to the coordinator census.

Background PIDs: {"generate": "1992661", "next-completion": "1993833"}. Generation started about 20:35Z. Expected generation and first-load completion within 20 minutes of that start (estimate). Outputs: /workspaces/kprog-raw/atetframe359/gen, next-decision.json, next-frame-chain.json, next-instruction-evidence.json, next-completion.done. Transfer address and port: next-transfer.json.

Exact next step: Read next-completion.done and completion-state.json after the existing pipeline exits. It records frames and bsame by printed word, reuses retained verdicts, loads one reserved changed B once, and lands an accepted change or saves and removes the candidate worktree. If next-error.txt exists, resume the first incomplete step only. Do not regenerate or repeat a completed load.

Blockers: no external blocker recorded. Incomplete steps and live processes are listed above.
