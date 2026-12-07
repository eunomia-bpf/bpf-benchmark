# xpair13: local bounded word-copy induction

Candidate 5c44e93251 restores the saved word-copy chain and uses a local zero-based cursor for each recognized ordinary word-copy loop. Its count mask is an identity on the statically proven native count range. The cursor advances eight bytes per iteration. Each iteration retains its original recovered scalar read or map read, followed by the original ordered word store and scalar-destination metadata clearing. The final native LEA, ADD, CMP and MOV materialize the exit registers and flags once, after the final store.

Focused checks pass 187,872 native-versus-lowered comparisons across all six recognized loops, 715 induction identities and seven negative recognizer cases. Comparisons cover counts 8 through 110, overlapping memory at separations -9 through 9, all four scalar/map tag combinations and four read-outcome sequences. Additional local-induction checks cover 618 bounded counts and 4,290 iterations; each count mask is an identity and each exit cursor equals eight times the floor of count divided by eight.

Design sentence: kprog/docs/design.md section 2 specializes the faithful interpreter to P, compiles B and submits B to the stock verifier. Per-program generation and the first-load protocol cover post-8wjan3. The existing post-jFjsww record stays with its retained B. Source and verification identity records accompany this request. Raw logs and scripts are retained at /workspaces/kprog-raw/xpair13/.

The named Tracee cohort starts at 0/2. The recorded x86 census starts at 299/385. Task counts cover this request; application census counts come from the coordinator.

Generation completed in 80.4 seconds. bsame reports different against the retained xpair12 B. The verdict-index claim returned 1 (reserved); its one first load refused at B38010 after 15,410 processed instructions with a 384-byte frame. Index add returned 0. The earlier B at 2032f57fbf retains its jump-sequence-limit verdict. This candidate's first refusal is the helper call at native P0x21c0, where helper length R2 retains unsigned interval 0..4294967295. The first refusal is not native P0x2190. The native reaching definition is MOV ESI,EBP at P0x21bb followed by MOV RDX,RBX at P0x21bd.

An additional 187,872 comparisons with nonzero unrelated registers and all initial arithmetic flags also pass, for 375,744 semantic comparisons in this session.

Tracee named 0/2 before and 0/2 after. The recorded x86 census remains 299/385; this task ran no census. Candidate 5c44e93251 and its restored chain are saved at /workspaces/kprog-raw/worktrees-saved/kprog-xpair13-20261207T005221Z. The task worktree is removed. Compiler intermediates are removed. Raw records and both retained B objects remain on PVC. No background job or pending claim remains.

Next: Restore the saved five-commit chain on current master. Trace all native predecessor edges into P0x21bb, the reaching EBP interval, and its MOV ESI,EBP helper-length transfer into P0x21c0. Preserve that interval through lowering only when the native paths prove it; retain a genuine semantic refusal. For changed post-8wjan3 B, compare against this retained B and use the verdict-index protocol before its one first load. Land when the named request gains acceptance.
