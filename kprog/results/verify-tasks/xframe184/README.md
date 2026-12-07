# xframe184: frame reduction and copy-tail interval evidence

Request post-0s9h2j at candidate c03109b5e370e12afc7da5b7f94e0ab02dfb7d3b
completed generation in the inherited pipeline in 928.4 seconds. Its frame
is 472 bytes (rounded call chain 480), down from 840 bytes at 4fac9fcf36.
The object has 112,322 instruction slots. There are 59 eight-byte frame
objects, 61 directly accessed offsets and 472 directly accessed bytes.
The entry has two zero stores. Objects 55–58 occupy offsets -448, -456,
-464 and -472, the last 32 bytes beyond the earlier 440-byte extent.
Original object identifiers for the 440-byte baseline are unavailable;
these final placements do not identify corresponding original lifetimes.
The three layout choices were 536, 536 and 472 bytes.

The inherited comparison against xframe181 reports different. The driver
claimed once (reserved, exit 1), loaded once outside the generation memory
limit, and recorded the refused verdict (add exit 0). The first refusal is
B32906 after 63,397 processed instructions. The verification source commit
is 42fcceacadeccb063f960d8a1beeaca6b036c403. This session read and summarized
those completed outputs; it performed zero generations and zero loads.

B32906 reads one byte from heap_ro_zero (16,384-byte value). Immediately
before it, the checker records offset interval 0..0xfffffffe. BTF maps the
address calculation to the generated MOV_LOAD using RAX and RCX. The
native proof maps that operation to P0x166e, MOVZX EAX, BYTE PTR [RAX+RCX*1],
after MOV ECX, ECX at P0x166c. The generated source restores
__x86_copy_tail_13eb before that operation. The native upper bound at the
copy-count capture has not been established here. Instruction evidence,
checker interval and native instructions are retained alongside the result.

Earlier verdicts remain with their own B: B336894 / P0x3e7 / 416 processed
at 40253dc308 (440-byte frame); B61083 / P0x2d8 / 74,539 processed; and B1 /
2 processed at 4fac9fcf36 (840-byte frame). This step adds the completed
c03109b5e3 verdict without regenerating or reloading those objects.

Counts before -> after, from the supplied snapshot:
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Candidate commits, all unlanded:
3bce217126 Preserve zero-extended ALU32 values in private spill webs.
901d8c235a Release completed scalar layout analysis tables before demand propagation.
c03109b5e3 Remove unread private spill components before frame placement.
The inherited nine private-storage lifetime tests passed. This session
makes no production change. There is no named acceptance to land.
The worktree was saved and dropped at
/workspaces/kprog-raw/worktrees-saved/kprog-xframe183-20261207T102240Z.
Raw objects and logs remain under /workspaces/kprog-raw/xframe183/.

Exact next step: restore the saved candidate chain in a fresh task worktree.
Trace the native count and tail-bit values at P0x13eb into the byte-tail
entry P0x166c and establish the source interval. If lowering loses an
established bound, preserve it through region-local storage or exact
rematerialization of the count/tail expression, keeping zero initialization,
zero extension and the scalar representation at P0x3e7. Generate only
post-0s9h2j, record its frame, compare with the retained c03109b5e3 B,
and claim/load a changed B once when the rounded frame is at most 512.
A genuine semantic refusal remains refused with its instruction evidence.
No background jobs remain. Blocker to landing: the recorded interval
refusal at B32906 / P0x166e. The measured cause and instruction evidence
complete this bounded step.
