# Compared iterator candidate verdict

xframe169 completed the retained candidate verdict and instruction mapping.
Candidate 632b88c3a40e67d674f7fcab76a45f8941c0ca4c was refused for
post-0s9h2j at B49051 after 16,777,217 processed instructions (limit
16,777,216); frame 448 B, rounded call chain 448 B, 338,539 B slots.
Earlier B at 6d789e5e7a remains refused at B48683 after 87,992 processed.
The one xframe168 load completed; its claim was reserved and its verdict
was added successfully. bsame.py recorded different bytecode. This session
performed zero generation, zero claim and zero load operations.

B49051 reloads fp-360 into R2 between native P0x146c (conditional branch)
and P0x1472 (test low bit), in filter_char_buf_equal. B49051 has no own
source row: the preceding BTF row is B49050/P0x146c and the following row
is B49052/P0x1472. This is the processing-limit stopping point; no visit
histogram was generated, so it is not identified as the dominant instruction.

The source count interval remains 8..4095, iterator 0..510, byte offset
0..4080. In this B, iterator reload is B48677 (previous B48675); the
compared edge B48829 refreshes the identical packed value at B48832..48837.
The retained log tail contains no interval-state observation at B48677.
The native semantics and the standard checker remain unchanged.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

No production change landed because this candidate has no named gain.
Saved and dropped xframe168, including candidate chain:
2d4d1494da, efd48a0f9a, e411dcdbec, 37797bcd90, 45ecffea81,
9a1ec15a18, 632b88c3a4. Saved patches:
/workspaces/kprog-raw/worktrees-saved/kprog-xframe168-20261207T040126Z/.
Raw B, verifier log and index verdict remain under /workspaces/kprog-raw/xframe168/.
Verify source: 42fcceacadeccb063f960d8a1beeaca6b036c403.

Exact next step: restore the saved candidate chain in the next task worktree;
use the single permitted processing-limit state diagnostic for this B to
measure visited instructions and source control-flow joins, then implement
the measured semantics-preserving convergence change. Compare each newly
changed B with the retained B and load it once through the index protocol.
Blocker: the representative still reaches the standard processing limit.
No jobs remain running and no infrastructure blocker was observed.
