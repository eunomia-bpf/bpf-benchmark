xframe184: completed inherited frame and verdict analysis; measured cause recorded.

Unlanded candidate commits:
3bce217126 Preserve zero-extended ALU32 values in private spill webs.
901d8c235a Release completed scalar layout analysis tables before demand propagation.
c03109b5e3 Remove unread private spill components before frame placement.
Production changes this session: none. Inherited nine lifetime tests passed.

post-0s9h2j: frame 840 -> 472 bytes; rounded chain 480; 112,322 instruction slots.
Inherited comparison different, claim reserved (1), one load refused, add 0.
B32906 / native P0x166e / 63,397 processed; offset 0..0xfffffffe against
heap_ro_zero value size 16,384. The copy-tail value is __x86_copy_tail_13eb.
Original B336894 / P0x3e7 / 416 and B61083 / P0x2d8 / 74,539 remain recorded.
This session: zero generation and zero loads; no named gain; no landing.

Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
Counts are the supplied snapshot, no census.

Worktree saved/dropped: /workspaces/kprog-raw/worktrees-saved/kprog-xframe183-20261207T102240Z.
No background jobs remain. Blocker: indexed interval refusal at B32906 / P0x166e.
Exact next step: restore the saved candidate chain in a fresh task worktree;
trace the count/tail source interval at P0x13eb through P0x166c. Preserve any
established bound via exact rematerialization or region-local storage,
keeping native values, zero initialization, zero extension and P0x3e7 scalar
form. Generate post-0s9h2j only; compare to retained c03109b5e3 B; claim/load
changed B once at rounded frame <=512. Keep any genuine semantic refusal.
Receipt: kprog/results/verify-tasks/xframe184/README.md.
