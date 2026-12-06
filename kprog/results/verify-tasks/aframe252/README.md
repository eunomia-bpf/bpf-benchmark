# aframe252: entry liveness and private capture layout

Saved compiler candidates on master base e75fc8040a. No landing, new B, comparisons, claims, loads or verdicts. Counts are the retained aframe250 counts.

33365034ed Restore measured native-region storage and capture scheduling candidates
d73350bad3 Recreate pure address projections close to their uses
405af18c58 Rematerialize constant scalar operations beside their uses
a61b6074bb Allow measured SSA interface allowances for focused region selection
f83d2cd5f2 Group private capture fields by alignment

The prior recut3 completes at 760/192 bytes, rounded chain 960 bytes, so the retained 728/192-byte candidate (928-byte chain) remains the starting point. Ordinary LLVM sinking gives 720/176-byte frames with the same rounded chain. Recreating casts and constant-index address projections in their use blocks gives 640/128 bytes (768-byte chain). PHI operands are handled on predecessor edges; memory reads and dynamic projections keep their evaluations. Extending this to scalar integer operations with a constant operand gives 608/96 bytes (704-byte chain). Stable field ordering by ABI alignment removes padding between byte tags and pointers: the private capture shrinks from 200 to 168 bytes and frames become 576/96 bytes (672-byte chain). All changes precede checking and follow design.md's faithful (no-sanitization) interpreter sentence.

| Candidate | Entry/helper frames B | Rounded chain B |
|---|---:|---:|
| retained field scheduling | 728/192 | 928 |
| prior recut3 | 760/192 | 960 |
| prior capture rematerialization | 712/200 | 960 |
| ordinary sinking | 720/176 | 928 |
| late projections | 640/128 | 768 |
| late projections plus capture rematerialization | 624/136 | 800 |
| recut after projections | 680/120 | 832 |
| late constant scalars | 608/96 | 704 |
| greedy allocator diagnostic | 600/96 | 704 |
| aligned capture plus late scalars | 576/96 | 672 |
| aligned rematerialized capture plus late scalars | 560/104 | 704 |

Best completed candidate: aligned capture plus late scalars, 672 bytes. The layout-scalar entry live peak is 276 bytes (37 virtual registers), nonrematerializable peak 260 bytes, generous-register spill lower bound 180 bytes, at machine block 13154 / IR do.body885908.i.i.i, COPY opcode 19. Resident entry storage is 347 bytes including the 168-byte capture. Helper peak is 168 bytes at block 95 / do.body784364.i.i.i, resident storage 16 bytes. The full measured frame objects and live evidence remain in the raw logs and frame-summary.json.

The final 70 fixtures each run 65,536 inputs before/after at O0 and O2. New cases cover branch and PHI-edge projection use, changed memory, retained variable projections and variable scalar operations, competing extraction allowances, and remapped interleaved byte/tag/pointer fields. LLVM verification passes. The earlier projection variants retain 238 debug types, 26 subprograms and a subprogram on each generated function; metadata.log records that inventory. Full BTF emission awaits B generation after the frame bound is reached.

The diagnostic greedy allocation gives 600/96-byte frames, the same 704-byte rounded chain as basic allocation on scalar.bc. It is kept as a separate diagnostic. No production allocator option changes.

The 256-byte boundary driver began extraction using the a61b6074bb executable; later repack/schedule/project stages use the f83d2cd5f2 executable at the same scratch path. The 128-byte driver uses f83d2cd5f2 throughout. This distinction is recorded for these compiler-intermediate measurements; no B or load verdict is attached to them.

Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Twenty manifest requests lack B. No request generation or load was started because the completed chains exceed 512 bytes.

Exact next step: read wide-stages.json, wide-frames.log, wide-live.log and the corresponding narrow outputs once the two boundary drivers finish. Keep the smallest complete rounded chain against the 672-byte layout-scalar candidate. Restore the five saved commits in a fresh task worktree. The best completed intermediate is /var/tmp/kprog-tmp/aframe252/layout-scalar.bc, generated from /var/tmp/kprog-tmp/aframe245/peak3-compact.bc with --repack, --schedule, function(sroa,simplifycfg,dce,sink),globaldce and --scalar-late. Continue reducing the 347-byte resident entry storage and the measured peak at do.body885908.i.i.i. Once every rounded chain fits 512 bytes, integrate the selected sequence into generation, generate eligible requests starting post-5VMIVk, compare with bsame.py, claim each changed B, load reserved keys once, and land on named gains.

Blocker: smallest completed chain 672 B exceeds 512 B. Worktree saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-aframe252-20261206T225231Z.

- wide: driver 537496, current child 539499 (reshape), expected finish 2026-12-06T22:53:55.586514+00:00; outputs /workspaces/kprog-raw/aframe252/wide-stages.json, /workspaces/kprog-raw/aframe252/wide-frames.log, /workspaces/kprog-raw/aframe252/wide-live.log.
- narrow: driver 543273, current child 543274 (reshape), expected finish 2026-12-06T22:56:04.439479+00:00; outputs /workspaces/kprog-raw/aframe252/narrow-stages.json, /workspaces/kprog-raw/aframe252/narrow-frames.log, /workspaces/kprog-raw/aframe252/narrow-live.log.
