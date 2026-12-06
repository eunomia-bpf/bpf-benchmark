# Tracee joined equality comparison

Request post-xKDiTz; Tracee named cohort 2/3 before this step. Restore the four production files of c125074413 and extend CMP/MOV/branch fusion to EQ and NE. At P+0x322c, CMP W22,#16384 precedes MOV X24,X12 and B.NE. The move and branch have no independent incoming edge. The existing fused macro captures operands before the move, computes all four original NZCV flags, performs the move once on each outcome, and branches on the original width comparison. W22 and its modulo-32 recurrence remain unchanged. This replaces the consumed-capacity iterator at the selected comparison with one scalar equality comparison.

The actual macro passes 198,084 comparisons over 32/64-bit EQ/NE, all capacity positions, arithmetic boundary values, aliased moves and every register/flag result. The actual emitter selects P+0x322c and rejects fusion when either intervening instruction has another incoming edge. The retained bounded-fill helper passes 16,384 cases. Python compilation and diff checks pass.

Generation and the changed-B comparison and first-load verdict follow in this receipt. Existing B at c125074413 retains its indexed refusal at 16,777,217 processed, B18978, frame 280 bytes.


Final verification: B at 2d172060eccb4af374319e9dd3e4f1ee3e17cb76 is refused; processed=16777217; first refusal instruction=B23631. bsame: different: rel .relkprobe/trusted sec kprobe/trusted. Shared-index claim status=1; mode=one-changed-B-load. Tracee named cohort 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Verification source commit 2d172060eccb4af374319e9dd3e4f1ee3e17cb76. One generated B, one comparison, one claim and at most one changed-B load; retained requests were not regenerated or reloaded.

Next: Restore saved production 2d172060eccb4af374319e9dd3e4f1ee3e17cb76; inspect B23631 and its DWARF/native location for post-xKDiTz at processed=16777217. Preserve this indexed verdict; generate and first-load only a changed B.
