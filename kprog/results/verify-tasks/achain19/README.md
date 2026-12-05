# arm64 Tracee copy-exit state evidence

Named cohort: post-pG39bL, Tracee trace_security_kernel_post_read_file. Accepted 0/1 before and 0/1 after.

Collected the achain18 diagnostic for B at 19d88126e5a2a218780ee4fbb67c140595a1bba1. The retained indexed verdict is refused at B15940 after 16,777,217 processed instructions, with a reported 504-byte stack. The retained capture segment contains 442,215 instruction visits at 5,165 distinct instructions. B19958/B19959/B19960 each appear 745 times; they prepare and destroy the numeric copy iterator. B18560/B18561/B18562 each appear 665 times. Native mapping places the copy exits at P0x2628 and P0x2870.

At B19972 (597 visits), the destination map-value offset has observed upper bounds 16,383 and 20,477, including a state with lower bound 1. At B19973, the copy length held at fp-464 is either 1 or in [1,4095]. B18574/B18575 show the same interval alternatives. The later zero store maps to P0x28c0. B18049/B18050 show the joined comparison Boolean 0 or 1 at P0x258c. The top cleanup states retain identical pointer offsets while their reference IDs change; evidence.json separates interval examples from those IDs.

Candidate e4964cf2d40c reapplied the saved joined-field and frame-storage transformations and changed dead-register insertion to match labels before preprocessor directives. Syntax compilation and source rendering passed. At P0x258c, the rendered cleanup writes the four registers proved dead: X0, X2, X21, X28. Generation completed for the single named request under the per-generation 6 GB limit.

bsame.py compared this candidate B with the retained B at 19d88126e5 and reported same, executable identity b264b9b107d06cc7cb9e4f8c9d1c1e0de610eed479b1e8fce647a22125c10381. The retained refusal was reused. There was no claim and no guest load. The source cleanup has no effect on emitted B, so it does not explain or reduce the observed checker work. Production source was not landed. The task worktree was saved and dropped; the shared production tree is unchanged by this task.

Production candidate: 267 additions and 5 deletions, plus 3 freeze-record additions. No test files were added. The candidate commit and patch are saved under /workspaces/kprog-raw/worktrees-saved/kprog-achain19-20261205T163249Z/. Raw generation, comparison, reconstructed source mapping and interval analysis are under /workspaces/kprog-raw/achain19/. The raw state capture remains /workspaces/kprog-raw/achain18/diagnostic/full-state.log.gz.
