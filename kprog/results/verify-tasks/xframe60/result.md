# Shared-base and offset analysis

Status: partial. Static shared-base counts, exact-value coalescing and constant-offset coalescing are complete. A tag-correlated variable-offset representation remains to be implemented. Production changes and landings: zero. The worktree was saved and removed; all analysis jobs completed.

| Application / pilot | Accepted before -> after | Recorded suffix frame | Rounded chain | Allocated pointer cells |
| --- | --- | --- | --- | --- |
| Tracee / post-MtIuQx | 0/1 -> 0/1 | 632 B | 640 B | 46 |
| Tetragon / post-6yvtCV | 0/1 -> 0/1 | 1016 B | 1024 B | 58 |

The frames are retained xframe59 measurements, not new compiler measurements. Full-application and 19-Tracee/33-Tetragon cohort counts were not refreshed. Earlier objects retain their recorded verdicts.

Strict SSA-origin analysis finds the following shared bases at pointer stores. Counts enumerate allocated representative cells and are not simultaneous path-state counts. Direct-bases JSON also records every other singleton base and each unresolved store expression.

| Pilot | Base SSA value | Representative IR cells | Scalar offsets | Whole-cell elimination | Frame after group |
| --- | --- | --- | --- | --- | --- |
| post-MtIuQx | %694 | %495, %497 | 0 | 0 | Candidate not emitted |
| post-6yvtCV | %13275 | %301, %311 | 0, 4096 | 0 | Candidate not emitted |
| post-6yvtCV | %433814 | %283, %286 | 0, 16 | 0 | Candidate not emitted |

Each listed cell has stores from additional unresolved expressions. A known common base for some stores does not establish a base-plus-offset recipe for every subsequent read. The broader flow-insensitive analysis in the raw directory merges all origins through pointer-cell cycles; it is not used as a path-state count.

The machine analysis intersects equality relations across predecessor blocks, tracks full-width register and cell copies, and kills definitions outside the tracked forms. Address-taken and partial-access cells are excluded. Its constant-offset extension tracks 64-bit affine differences through ADD_ri and SUB_ri. It removes a complete cell only when every read has an available retained source cell; retained sources are protected from subsequent elimination. Fixed offsets would be materialized at reads. There were zero eligible whole-cell groups, so no offset storage was emitted.

| Pilot | Analyzed pointer reads | Equal-base read sites | Constant-offset read sites | Removed cells | Exact analysis seconds | Constant-offset analysis seconds |
| --- | --- | --- | --- | --- | --- | --- |
| post-MtIuQx | 17006 | 28 | 28 | 0 | 10.63 | 47.84 |
| post-6yvtCV | 11404 | 10 | 10 | 0 | 15.94 | 71.47 |

Both candidate MIR files match their xframe59 inputs except trailing whitespace. No compiler command, gen.py generation, new object, bsame object comparison, vindex claim, checker load or new verdict was needed or issued. Compile time: zero; there is no new compile measurement. No production path or freeze row changed.

The task worktree began at 6b72c48f19. Inputs are the xframe59 suffix MIR derived from xframe57 inputs generated at 5a596aad976ba2952dff96c896a768d1ec5e54ee. Source-identity.json confirms the worktree header, shaping script and packet-bounds source match that replay source. The worktree was saved under /workspaces/kprog-raw/worktrees-saved/kprog-xframe60-20261205T142124Z and removed. Raw scripts, logs and JSON are in /workspaces/kprog-raw/xframe60; candidate MIR is in /var/tmp/kprog-tmp/xframe60. Exact-mode source and initial analysis logs are retained in the raw directory. The initial exact parser excluded immediate stores; the completed exact analysis explicitly handles them.

Exact next step: derive a tag-correlated base-selector and scalar-offset representation for Tracee slot 494 / IR cell %496. Start from kprog/results/verify-tasks/xframe58/stores.tsv and reads.tsv, its full post-MtIuQx-slot.json in /workspaces/kprog-raw/xframe58, and this receipt's post-MtIuQx-direct-bases.json and post-MtIuQx-affine.json. Preserve every reaching alternative, including scalar and helper-derived values; the present analysis has no proof that the tag eliminates any unresolved alternative. The Tetragon shared groups above provide additional concrete base/offset examples. Once a complete representation is proven, implement it in a fresh task worktree, generate with its gen.py, record each group's frame and compile time, compare changed objects using bsame.py, and claim/load/add only a pilot whose rounded call chain fits 512 B. Land only after its recorded acceptance.

Blocker: base sharing at selected stores does not cover complete representative lifetimes. No background PIDs remain. No timing, performance or paper work occurred.
