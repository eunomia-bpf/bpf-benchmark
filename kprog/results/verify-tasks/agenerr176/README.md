Tracee post-xKDiTz: iterator-head state diagnosis

The completed agenerr175 capture of B at 15d6b6141f6f618226dffa2a41737f695b6903dd contains 530072 instruction records over 15999 distinct instructions. This receipt records the measured loop-carried state and completes the diagnostic alternative in the task brief. It makes no production change. No generation, comparison, claim, ordinary load, diagnostic load or landing was performed in this task. The retained processing-limit refusal remains attached to that B: processed 16777217; first reported instruction B52235 / P0x45e0; total_states 1466063; peak_states 37418; checker stack 384+0; conservative rounded executable-section frame sum 416 B.

The three heaviest iterator-next heads in the retained rotating capture are:

| B | Native head | Captured call records | Paired iterator references |
|---|---|---:|---:|
| 55133 | P0x4938 | 112 | 56 |
| 56162 | P0x4a54 | 110 | 55 |
| 54143 | P0x481c | 108 | 54 |

The earlier histogram's highest instructions include iterator destruction, including B56275-B56277 and B55246-B55247. The native labels, rather than the preceding subtraction comment, locate the iterator heads. BTF line mappings are retained in loop-head-evidence.json.

Within the same iterator reference, the observed differing fields are:

- B55133: R0, R6, R9, fp-8, fp-192, fp-360.
- B56162: R0, R6, R9, fp-8, fp-64, fp-192.
- B54143: R0, R6, R9, fp-8, fp-64, fp-192.

R0 is the iterator result and fp-8 contains its active/depth metadata. R6 changes from zero to a nonzero byte interval [1,255]; R9 changes from zero to an index interval [1,4094]. fp-192 changes initialized-byte descriptions (00??????, 0m??????, mm??????). B55159 and B55235 write fp-360 during the generic native load/store at P0x4938's body. B56188/B56264 and B54169/B54245 write fp-64 in the corresponding bodies. These source mappings identify byte-related spill activity; they do not assign every stack cell to a unique native variable. The observed state differences are not a complete backwards liveness proof.

Across separate iterator references, additional fields differ. At B55133: fp-40, fp-80, fp-208, fp-264, fp-320, fp-328, fp-336, fp-352. At B56162 and B54143: fp-40, fp-80, fp-208, fp-264, fp-320, fp-328, fp-336, fp-352, fp-376. The fp-320 remaining-length interval includes [0,16384] and narrower entry intervals; it does not differ within an iterator reference in this capture. This separates entry-path variation from loop-carried byte/index changes. The evidence establishes these differing states, rather than attributing the full processing count to a single scalar.

analyze-heads.py parses full `from ... to ...` state snapshots from the existing compressed capture, pairs them by iterator reference, and compares iterator return and backedge states. It removes numeric scalar/reference identities for the value comparison and retains iterator depth/state. It does not use the trailing refs identifier as a register value. It compiled successfully and processed 112/110/108 next snapshots and the same numbers of backedge snapshots. Complete differing values and representative states are retained in loop-head-evidence.json. stack-writes.json records the mapped byte-related stores and the fp-192 direct-write scan. The scan found no direct stores to fp-192 through fp-185 in the three main-section bodies; its initialization changes may occur through called code.

Source capture: /workspaces/kprog-raw/agenerr175/diagnostic/full-state.log.gz. Existing histogram and instruction evidence were read; this task added no capture. Raw analysis: /workspaces/kprog-raw/agenerr176/. Candidate 15d6b6141f's eight production/test paths were restored cleanly onto master 72fe8d0b5d in the task worktree for source inspection. The unchanged restoration was saved and the worktree removed at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr176-20261207T154728Z. No production commit was made.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications were not generated or loaded.

NEXT: implement a scoped per-iteration byte result in the generic bounded-copy lowering at append_bounded_copy, using B55133 / P0x4938 as the measured head. First establish native backwards liveness for x18, x17 and NZCV at the backedge; retain every exit's final byte, next index, flags and ordered memory operations. Keep pointer/read-fault behavior intact. Restore 15d6b6141f in a new authorized task worktree, open the touched frozen paths with this instruction evidence, implement and run focused semantic tests. Generate only post-xKDiTz, compare to agenerr174's retained B using bsame.py's printed word, record rounded frames, then claim and load a changed B within 512 B once. Land only on the named request's gain; otherwise retain its own verdict and save/drop.

Blockers: no external blocker. The scoped lowering, semantic tests and its first generated-B verdict remain the exact next implementation step. No background job was started or remains owned by this task.
