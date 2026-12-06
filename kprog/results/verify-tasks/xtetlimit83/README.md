xtetlimit83: loop-carried cursor interval classes at the processing bound

The diagnostic step is complete. No production change was made or landed.
The retained candidate is 5fc9d038a101ec447fc6ee654b20b9665c11dff2, following
84820b5159, 97048f0ab9, acb5976198, 1a5b59df06 and 35345fb575. These remain
unlanded, saved under /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit80-20261206T081132Z/.
No task worktree was created because this step established instruction evidence
without selecting a semantics-preserving production transformation.

Retained ordinary verdicts at 5fc9d038a1: post-13aOPX refused at B35891 after
16,777,217 processed instructions; post-1O5BCt retained the equivalent indexed
refusal. Frames are 504 bytes. vlog-ordinary.tsv summarizes that earlier load.
This session generated no B, performed no bsame comparison, made no index claim
and performed no load. The twelve other requests were untouched. On retained
landed source, Tetragon accepted 0/14 -> 0/14 and refused 14/14 -> 14/14.
Other applications retain their previous counts and verdicts.

The predecessor's single diagnostic of the retained B completed from
2026-12-06T08:10:22Z to 08:13:53Z, with driver and analysis exit 0.
Its rotating full-state capture remains at
/workspaces/kprog-raw/xtetlimit82/diagnostic/full-state.log.gz.
interval-classes.json records that file's SHA-256. The capture has 800,874
instruction visits across 1,195 instruction indices in the predecessor's
histogram. It describes a retained log window, rather than a whole-run census.
The separate diagnostic loader record says refused. vlog-diagnostic.tsv has no
processed count or first-refusal index because its diagnostic log has no final
checker summary. It supplies neither field for the indexed ordinary verdict.

Measured classes (scalar identifiers removed; per-instruction annotation
strings, rather than simultaneous states):

| Instruction | Native source or value | Visits | Classes |
| --- | --- | ---: | ---: |
| B35881 | reload r15d from fp-360 | 3,486 | 128 |
| B35882 | r15d + 4*(count & 7), modulo 2^32 | 3,486 | 206 |
| B35886 | native P0x2387 r10d copy | 3,486 | 206 |
| B35891 | native P0x2393 exit copy | 1,293 | 200 |
| B35893 | copied address offset & 1023 | 1,292 | 6 |
| B35898 | full cursor spilled to fp-496 | 1,790 | 192 |
| B35900 | native P0x239c cursor + 4 | 1,790 | 192 |

B35891 has 1,292 R3 annotations; its last instruction visit lacks that
annotation. No omitted register annotation is inferred. B35890, the native
P0x238d backedge, has 3,155 instruction visits and no inline register annotation.
Its target is B33665. At B33672, on body entry, the cursor has 163
classes across 1,947 visits; the masked copy at B33676 has six. The captured
33667->33672 edge has 2,078 records, with 163 R3 classes and 102 fp-360 classes.
The capture has no explicit from-35890 edge-state record; the preceding
B35886 annotations identify the full cursor carried to the backedge.

The interval family is the full native cursor, not only the masked address.
P0x21f1 computes r15d = r10d + 12, stored at B33808 to fp-360. P0x2379..2381
adds 4*(count & 7) to r15d, modulo 2^32, and P0x2387 assigns the result to
r10d. At B35881, frequent r15d classes include [120,1000] (153 annotations),
[1001,1024] (124), and [84,1000] (118). At the exit copy, frequent full-cursor
classes include [1001,1072] (29), [1073,1260] (28), and [1061,1220] (27).
The source comparisons explain the 1000/1001 partition: P0x2235 compares full
r15d with 1000 (B34259), and P0x231a compares full r10d with 1000 (B35421).
Both select whether a native memory read occurs. Native instructions and BTF
source mappings are retained alongside the class counts.

Moving the later 0x3ff mask into the loop-carried full cursor has not been
established as equivalent. The full value feeds those comparisons in the next
iteration. For example, the arithmetic substitution r10d=1025 -> 1 changes
the subsequent r15d>1000 comparison from 1037>1000 to 13>1000. This is an
algebraic distinction, not a claim that this concrete input was observed.
The six masked-copy classes therefore do not justify replacing the full cursor.
The trace localizes interval growth to the cursor recurrence and its native
comparison partitions; it does not assign the entire processed count to them.

Next step: restore the saved six-commit chain in a fresh xtetlimit worktree.
Trace the full-cursor and masked-address uses at P0x21f1, P0x2235, P0x231a,
P0x2381 and P0x2393 before choosing a lowering that preserves both full-width
comparison decisions and bounded address arithmetic. Use this completed
capture without another diagnostic load of this B. Check a selected change on
the two representatives: generate, bsame, then claim and load each different
unindexed B once. Land on a named gain, then cover the other twelve.

The diagnostic completion criterion in the task prompt is met. No production
candidate or named gain is asserted. No background job remains. The remaining
implementation issue is a source-equivalent treatment of the full cursor;
no source, kernel, benchmark setting, checker limit or paper was changed.
