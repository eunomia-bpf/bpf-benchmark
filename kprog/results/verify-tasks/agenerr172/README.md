# Tracee iterator field provenance and completed candidate verdict

Request: `post-xKDiTz`, application Tracee. The completed pipeline generated B at `336c922b4a51276414231471f12fd42623cdf549` and used the same verification source commit. The pipeline compared it with the retained B using bsame: `different: rel .relkprobe/trusted sec kprobe/trusted`. Its claim was reserved (exit 1), and its single load was refused. This task read the completed outputs and summarized the existing checker log; it issued zero claims and zero loads. The generation, collector, receipt updater and transfer server PIDs recorded by agenerr171 have exited.

Counts: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. No other application was generated or loaded.

## Verdicts tied to their B

| B source | Final instruction / native mapping | Processed | Total states | Peak states | Frame evidence |
| --- | --- | ---: | ---: | ---: | --- |
| e26e213a21 | B53595 / P0x4850 `ldr x9, [x8]` | 16777217 | 1444590 | 44618 | checker 384+0; static rounded sum 416 B |
| 336c922b4a | B66634 / shared helper line 302, `if (mode >= 2)`; caller B35249 / P0x39d8 `str x0, [sp, #88]` | 16777217 | 1449016 | 40490 | checker 384+0; static rounded sum 416 B |

Both B retain their refused verdicts. The second load reports max_states_per_insn 88. The completed candidate's final instruction is in `.text`, so its native source mapping uses the caller rather than attributing the helper line to P0x4850.

## The eight fields at the retained iterator heads

The e26e213a21 capture records B50682/P0x44c8: 96 visits and 96 snapshots; B52654/P0x4700: 96 visits and 96 snapshots; B54626/P0x4938: 92 visits and 93 snapshots. Snapshot differences alone do not establish that each field affects state convergence.

| Field | Source / role | P reads after iterator? | Consequence |
| --- | --- | --- | --- |
| fp-8 | Generated numeric iterator object; B52652-52654 passes fp-8 to iterator-next | No native value; iterator protocol reads it | Retain iterator lifetime and destruction |
| fp-192 | Shared temporary; earlier recurrent-word high half and later byte-load output | No retained native value; B52699-52702 passes fp-192, size 1, to helper 0x71, then B52703 reads that new byte | Direct-slot liveness omitted the helper's indirect output write; retain the memory operation |
| fp-264 | x10, native structure address, e.g. P0x4624 `add x10, x9, #0x10` | Yes: P0x477c `mov x8, x10` on either exit | Carry payload and tag |
| fp-304 | x9, native loaded word / address | Yes: P0x47d0 `cmp x9, x11` is reachable without replacing x9 on either exit | Carry all native bits and tag |
| fp-320 | x13, masked native length from P0x46dc `and w13, w8, #0xfff` | Zero-byte exit overwrites it at P0x4720; bound exit reads it at P0x4760 | Carry the native 1..4095 length at the head |
| fp-328 | w22, remaining length; P0x4654 `sub w22, w22, w13` | Yes: P0x4768 `sub w8, w22, #0x1` | Keep exact 32-bit subtraction; this step establishes no tighter interval than the W-register range |
| fp-336 | x12, native loaded structure value, e.g. P0x467c `ldr x12, [x12]` | Yes: P0x4790 `add x13, x12, #0x18` | Carry payload and tag |
| fp-344 | x8, native destination address from P0x46f0 `add x8, x23, x8` | Zero-byte exit replaces it; bound exit reads it at P0x475c `strb wzr, [x8, x15]` | Carry the destination pointer through the bound exit |

The same native roles apply at all three heads. `native-field-paths.json` records first read/overwrite paths from both exits of each head. It treats calls conservatively; explicit native read witnesses above do not depend on that convention. The existing conservative native liveness routine reports only x0 and x20 dead at each head. The six mapped native values each have an explicit read path, so none can be cleared unconditionally. The fp-8 and fp-192 differences belong to generated storage and need their indirect helper effects considered separately.

`retained-loop-head-evidence.json` preserves all observed intervals, including the remaining length's 16384, narrower nonnegative intervals and full 32-bit range. Observed intervals are diagnostic evidence rather than a proof of an additional native bound.

## Result and next step

The completed candidate remains a saved, unlanded candidate. No production change was made: the field analysis found no whole native value overwritten on every exit before its next read. The unused task worktree is dropped. Source analysis used master c85a09303f and the retained e26e213a21 proof object; the full raw analysis is under `/workspaces/kprog-raw/agenerr172/`.

Next: derive a native invariant for w22 at P0x441c, P0x4654 and P0x488c from the reaching length definitions and guards, including modular subtraction. If a tighter invariant follows from P, preserve it through lowering while keeping memory order, NZCV and all exit values. Separately resolve helper output-byte liveness for fp-192 and iterator-object lifetime for fp-8. Restore saved candidates 9e5c64509c, c5afd4e876, bcbd098b4b, 4156887568 and 336c922b4a in one task worktree before changing their lowering; resolve only the freeze-open rows if restoration conflicts. Generate only post-xKDiTz, compare with the most recent retained B by bsame's printed word, and use vindex for one first load of a changed B with a rounded chain at most 512 B.

Blocker: no landed acceptance for post-xKDiTz; this step has no native interval proof supporting a narrower w22 representation. No background jobs remain from this task.
