# Arm64 Tracee comparison-loop state evidence

The named Tracee cohort retains 0/3 accepted and 3/3 refused. post-BYpc61, post-JKA8lH and post-xKDiTz retain their indexed refusals at B source commit 293dc6ce94, each with 16,777,217 processed instructions. This session generated zero B and performed zero ordinary loads. Its single permitted state-capture diagnostic for retained post-BYpc61 completed and leaves that indexed verdict unchanged.

The capture contains 564,354 instruction visits at 12,422 distinct B instructions within the retained 1,073,741,823-byte state buffer. B5212 through B5217 each appear 3,462 times and map to the next comparison loop beginning at P 0xce4. At B5212, differing R3/R6 states include bufs map-value pointer intervals; R6 includes upper offsets 16345, 16347, 16349 and following even increments. The captured states also include another map-value identity. B7282, the stopping location mapped to P 0x397c, appears 18 times and has no differing inline register samples.

The local read clamp maps to B5142/B5143 in the first comparison loop, preceding native P 0xc50. B5142 branches on R1 <= 60, and B5143 assigns 60. Each appears 87 times. Captured incoming R1 has the interval [60,62] and var_off (0x3c;0x2); the assignment path has R1=62. Reference identifiers were stripped before comparing the focused register states. The branch therefore separates the two abstract counter values before the assignment.

The comparison-region planner appends the remaining instruction indices and returns immediately after its first match. The next comparison loop at P 0xce4 retains its ordinary lowering, and its changing map-pointer intervals identify the measured state-growth site. The capture does not establish that eliminating the earlier clamp branch alone resolves the processing limit. instruction-evidence.json contains the instruction and register evidence.

The recovered chain was restored as c888b8ee99, a9a42c7104 and 790fcf4f51, saved at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr28-20261205T133236Z, and the worktree was removed. No new production implementation or production landing was made. The design sentence relevant to a continuation is design.md's generation and LTO pipeline: the existing native program is preserved and its typing invariants are expressed during lowering.

The diagnostic used the retained B and verify_guest.py transferred by agenerr27. Its source and verification commit is 293dc6ce947ed8413b8292a6a140d869e5060136. summary.json records B, archive, image/checker provenance references and capture counts. Full metadata and compressed logs are under /workspaces/kprog-raw/agenerr28/diagnostic/; the archive, histogram, focused states and source map remain under /workspaces/kprog-raw/agenerr28/. The collector and dedicated transfer server have exited. No jobs remain pending.

Continue from result.md. This session completes the task's measured-cause-and-instruction-evidence endpoint.
