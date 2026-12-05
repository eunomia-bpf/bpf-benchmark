# post-TNNfTY continuation

The retained aframe58 batch-001 B at b9497820b0a7feffce43a288f41172837bdcfb15 was refused at B7701: a four-byte stack write at offset -520. The checker processed 4,382 instructions, recorded stack depth 512+0 B, and stopped before the earlier processing-limit site. Its existing load was added to the shared verdict index under aframe58; this recovery generated and loaded zero B.

Tracee named cohort: accepted/refused 0/1 before and 0/1 after. No application-wide census was run. Earlier verdicts remain attached to their B and source commits. The retained aframe57 B at 8ecbca9c9a reached B49528 after 16,777,217 processed instructions with stack depth 480+16 B; its latest processing-limit evidence identifies native 0x28d8, ldr x14, [x13, #8], generated source line 58618, and 980,025 total states.

Verification source: c65d03ba6587a59916d4e33853e8757c12664b10. The manifest, request context, compressed checker log and verdict table preserve the aframe58 load association. Production candidates remain in /var/tmp/kprog-worktrees/kprog-aframe58. Next step: reduce live pointer/tag state while keeping the generated stack frame within 512 B, then compare a changed B with bsame.py and claim its first load. Native P, the checker and kernel are unchanged.
