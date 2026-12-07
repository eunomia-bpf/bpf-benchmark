atetframe359: numeric stack-release group positions.

State: new candidate refused; first verdict indexed; candidate saved and worktree removed.

Completed capture from atetframe357 was read; no new diagnostic capture was submitted. The three heaviest captured loop heads are B78985/P0x195c (686 visits), B78699/P0x1950 (680 visits), and B78001/P0x1a60 (5 visits). At each of the first two heads R1 takes ten exact values 8,16,24,32,40,48,56,64,72,80. At the third head R1 has zero and two scalar identities; R2 has three scalar identities with interval 4..4092. Stack fp-168 has three printed forms, fp-176 three scalar identities, and fp-192 five scalar identities with interval 0..0xfff7. Annotation omissions are not reconstructed.

The hot heads belong to helper-clobber stack release. The old lowering carries an eight-byte group cursor around the latch. The candidate reconstructs each exact cursor as clipped_first + 8*numeric_position, with ceil((clipped_end-clipped_first)/8) groups. Clipping, each ordered byte environment read, tag clearing, native registers, exits and NZCV retain their semantics. The native branch of the iterator uses an ordinary for loop.

Production commits: ecdaf2b049 opens the two paths with capture evidence; 77f7336f63 enumerates released stack groups with exact numeric positions. The preceding 17 saved commits from fd22f18c50 were restored onto current master. Design: validation step 2 specializes the faithful interpreter into B for stock checking.

The two existing stack-release tests passed, now compiling and executing both iterator branches. They compare bytes, the complete ordered environment-read sequence and tag results for clipped intervals, arbitrary endpoints and signed wraparound edges. Only post-BZEDvA is generated; CPUs 8-19, one generation process, generation-only 6 GiB limit. Loads use a 16 GiB Spark guest outside that limit. Verification-tool commit: a8a175f07dfddceb184ddb70209e77c37ac75ac2.

Retained B at 0a6b92a808 remains refused: processed 16777217; first refusal B83381/P0x196c; direct frame 488 B; rounded chain 512 B. Every indexed verdict stays with its B.
Candidate decision: {"state": "reserved", "comparison": "different: btf rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "frame": {"functions": [{"name": "trusted_arm64_arm64_sim_xdp", "frame": 416, "rounded": 416}], "rounded_call_chain": 416}}.
New B: refused; processed 16777217; first refusal B89571/P0x1974; frame 416 B; rounded chain 416 B.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals belong to the coordinator census.

Background PIDs: {"next-completion": "1993833"}. Generation started about 20:35Z. Expected generation and first-load completion within 20 minutes of that start (estimate). Outputs: /workspaces/kprog-raw/atetframe359/gen, next-decision.json, next-frame-chain.json, next-instruction-evidence.json, next-completion.done. Transfer address and port: next-transfer.json.

Exact next step: Read next-instruction-evidence.json and next-decision.json. Continue from the newly measured instruction with native semantics and NZCV kept, and a rounded chain at most 512 B. The new candidate commits are saved under worktrees-saved; issue no repeat load.

Blockers: no external blocker recorded. Incomplete steps and live processes are listed above.
