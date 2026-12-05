# x86 auxiliary-frame pilot measurements

Candidate source: 217692fee6f9ac2003cf83d47d5d80a1466d34c9, Reuse direct private frame cells during x86 MIR lowering. The candidate contains 173 production additions and 47 deletions in two files. It remains an unlanded candidate. This session adds receipt and static-analysis files only.

The completed xframe48 generation produced both named requests. Measurements use executable-section R10-relative memory accesses. Both generated B differ from their retained xframe46 B and from the latest verdict-index B (xcensus22), as recorded by bsame.py. Neither candidate fits the 512 B frame limit, so both received an offline-frame-limit decision, with zero guest loads and zero verdict-index claims. Their existing refused verdicts remain attached to the earlier retained B.

| Application | Request | Earlier smallest frame | Candidate frame | Scoped accepted before | Scoped accepted after |
| --- | --- | ---: | ---: | ---: | ---: |
| Tracee | post-MtIuQx | 628 B | 640 B | 0/1 | 0/1 |
| Tetragon | post-6yvtCV | 720 B | 728 B | 0/1 | 0/1 |

These are named-pilot acceptance counts; application census totals were not recomputed.

The direct-cell reuse pass ran. Lowering metadata records 7,765 merged definition intervals for Tracee and 35,577 for Tetragon. Selected packed MIR has 80 declared cells totaling 629 B for Tracee and 91 totaling 728 B for Tetragon. Generation frame-choice metadata records Tracee alternatives 1008/640/640 B and Tetragon alternatives 1024/1024/728 B.

The retained pressure.py computes backward whole-cell liveness over the selected packed MIR CFG. Direct cells are live across reads until a full-width definition; partial stores retain the cell. Address-referenced cells are excluded and keep their identity. Full per-cell records and the peak cell ids are in the two pressure JSON files.

- Tracee: 78 direct cells; peak 77 cells / 612 B at block 64101 exit (76 eight-byte cells, one four-byte cell). Address-referenced cells: 0 and 2. There are 39 direct cells live at entry in this whole-cell model.
- Tetragon: 90 direct cells; peak 90 cells / 720 B at block 452748, stack-operation index 110 (all eight-byte cells). Address-referenced cell: 0. There are 59 direct cells live at entry in this whole-cell model.

The remaining frame evidence is the overlapping lifetimes in the current whole-cell model after reuse. These byte totals describe that allocation model; they are not byte-range liveness or a semantic minimum frame size. The next investigation is the partial-width accesses and entry-live cells at these peaks, followed by a faithful storage or lifetime transformation if the evidence supports one.

The completed generation and selected B remain in /workspaces/kprog-raw/xframe48/gen/. Decisions remain in /workspaces/kprog-raw/xframe48/loads-gen/decisions/. New static evidence lives in /workspaces/kprog-raw/xframe49/ and is copied here. Verification-source commit is retained in each decision JSON. The prior session recorded 32 storage-reuse checks and 16 definition-web checks; this session ran static frame measurement, object comparison, load gating, and CFG liveness analysis.

The xframe48 worktree was dropped after saving its commit patch to /workspaces/kprog-raw/worktrees-saved/kprog-xframe48-20261205T091409Z/. No production change was landed. Both pressure analyses finished; no background jobs remain. Compiler intermediates for xframe48 were removed after analysis.
