# xframe151 result

B at 07df671165e36695c526fcf72f7ea431db7dc52d for post-0s9h2j
is refused: 24,784 processed, first refusal B332633, frame 448+0,
rounded call-chain frame 448 bytes, one .text helper, 336,021 slots.
The comparison with B at 5826641970 was different. xframe150 made
one reserved claim, one load, and a successful index add (exit 0).
This session read that retained verdict with zero new claims or loads.
Verification code commit: 42fcceacadeccb063f960d8a1beeaca6b036c403.

The refusal occurs before the 16,777,216-instruction processing limit.
B450 restores a map-backed value from fp-280; B451 restores a separate
tag with interval 1..256 from fp-288. At B332629 the low tag byte may
be 4 (STACK). B332630-B332633 then add the private arena top to the
map-backed value. The checker declines pointer-plus-pointer arithmetic.
BTF maps the failing group to generated line 836:
MOV_STORE_REG, address base R14, source R12, width 32, displacement 24320.
The origin of the value/tag mismatch and its semantic reachability are
not established. instruction-evidence.json preserves the exact states,
BTF records, object identity, indexed verdict, and log identity.
No processing-limit capture was needed for this type refusal.

Counts before -> after (supplied application snapshot, no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
No production change or landing was made in this session.

The completed xframe149 candidate worktree was saved and removed:
/workspaces/kprog-raw/worktrees-saved/kprog-xframe149-20261206T230623Z/.
Saved commits: 69a71c50c5 (recovered POP chain), 5826641970
(eight-cell 32-bit tag words), 07df671165 (matching helper binding width).
The objects and raw logs remain under /workspaces/kprog-raw/xframe149/.
There are no running jobs owned by this session.

Exact next step: recover the saved candidate commits in a fresh task
worktree on current master. Trace native R14's value and tag definitions
through the saved-cell/return/POP lowering to generated line 836.
Determine whether STACK can accompany this map-backed value in P;
correct only an established lowering defect while preserving P's value,
type and stack invariants. Keep a semantic refusal when established.
For a changed B, generate post-0s9h2j, compare with the retained B at
07df671165 using bsame.py, and use the one-load claim/index protocol.
The blocker to landing is the named request's recorded type refusal.
