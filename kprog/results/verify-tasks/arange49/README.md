# Arm64 copy cursor and frame evidence

The two named Tetragon representatives are post-3JT6pR and post-7d0EC6. Their retained B before the copy-loop lowering has main/helper direct frames of 512/40 bytes and 219998/69 instructions. Their retained B after that lowering has main/helper frames of 616/32 bytes and 221745/64 instructions. retained-frame-comparison.json records both objects and every directly addressed frame offset.

The arange48 block-1877 forty-cell witness maps to the numeric iterator at generated C line 7997, source loop 0xb9c. The source initializes X11 at 0xb94 and increments it at 0xba8. The lowering additionally assigns X11 from the iterator multiplied by eight on each iteration. loop-values.json records that duplicated cursor and the original spill identifiers. The thirteen positions from -520 through -616 retain their earlier lifetime evidence in arange48. The source identities of the remaining mixed-use spills and the 32/224-byte aggregates remain an open attribution step.

Candidate source 733559f345 removes the iterator-derived X11 definition, preserving the existing native cell and increment. Its net change relative to restored source a752791fc9 is three production lines added and three removed, plus one current freeze-open row. Its generated C differs from arange47 only by that removed assignment and the worktree include path. source-comparison.json records the exact difference for each representative.

cursor-semantics.json checks cursor values, ordered memory offsets, comparison operands, and final cursor for all 256 unsigned eight-bit bounds against the unchanged source loop. Both sequences agree. Syntax compilation of kprog/verifier_shaping.py passed. A first edit targeted the adjacent 32-bit pattern; its generation was stopped before completion, that pattern was restored, and generation restarted for the measured 64-bit loop.

Both candidate generations completed with exit 0. bsame.py reports different executable relocations for both candidates. Each retains a 616-byte main frame and a 32-byte helper frame, rounded together to 672 bytes. Neither candidate was loaded. lifetimes-summary.json records that removing the duplicate cursor reduces the main conservative peak from forty to thirty-nine cells, while the allocation still uses forty-two colors. The fixed 280 bytes and thirty-nine live eight-byte cells give a 592-byte conservative main-frame floor. The main frame would need to fit within 480 bytes with this helper, so the measured duplicate removal is insufficient.

Counts accepted/refused before -> after remain Tetragon 0/15 -> 0/15 and Tracee 0/6 -> 0/6. No acceptance gain, production landing, or new guest load is recorded. Old verdicts remain attached to their retained objects.

Raw generation and diagnostic output is under /workspaces/kprog-raw/arange49/. Source commits and patches are retained there in source-commits/. See result.md for the live generation state and exact next step.
