# cparm10: Tracee recurrent-word state measurement

Named arm64 Tracee post-rLjXt6 accepted/refused: 0/1 -> 0/1. The indexed B at 0517ff5ce5 retains its refusal at B8183 after 16,777,217 processed instructions and rounded 448-byte frame chain. This session performed no stock-checker load and acquired no claim.

The cparm9 capture is complete. B15063-B15065 each have 1,799 visits and map to P 0x2a3c, the typed stack reload. B7427-B7429 each have 1,289 visits and map to P 0xd90, the copy-length setup. Their immediate instruction values remain constant. The enclosing parent-state records carry 1,289 distinct fp-296 intervals at B7427 and 1,455 at B15063. B15013 writes this slot for P 0x377c, sub w23, w23, w13. The evidence file retains the observed signed intervals and counts separately from the local instruction states.

Candidate 0517ff5ce5 was restored on master 2345a2d7a3, adapting the bounded-fill fallback to the existing byte loop. Current master already emits an exact four-byte reconstruction at the measured W23 subtraction. An additional late rewrite was removed because the earlier emitter already handles that instruction. Final candidate 86c2598cd6 has 25 added and 18 removed production/evidence lines against its base; its effective production changes are the saved late-selected typed-stack binding and bounded-fill helper restoration.

The first generated B at f174725fa1 has a 352-byte main frame and zero helper frame, rounded chain 352 bytes; the comparison found a different B and no retained indexed verdict. The source contains the existing exact recurrent-word reconstruction. It was not loaded. A final-source generation at 86c2598cd6 is running; its source, comparison and verdict belong in a continuation before any landing. Arithmetic projection checks covered 90,081 pairs and source-label isolation; the proposed redundant rewrite was then removed.

Raw outputs and prepared comparison/package/collection scripts are under /workspaces/kprog-raw/cparm10/. The final generation and exact continuation commands are recorded in result.md.
