# xframe74 completed frame measurement

The completed generation of request post-0s9h2j uses candidate 76e3eae542900e29e1e838a376f31bfda74ab6dd with a stable source identity. Generation and layout measurement both exit 0. The bytecode differs from the retained object at 2fba750ce3 according to bsame.py. The new object SHA-256 is ea170921ed0995a8cd6a6e59f3ed1d3412304ebe125ef11aabbf14be8db582bf.

The final frame remains 808 bytes, with an 832-byte rounded call chain; the retained frame and rounded chain are also 808 and 832 bytes. The measured chain exceeds the standard 512-byte bound by 320 bytes. This is a layout measurement, with zero claims, checker loads or new verdicts. The candidate remains unlanded. The fourteen focused tests recorded at 76e3eae542 pass.

The final layout has 101 cells of eight bytes each. The next deepest cells are recorded below. Instruction indices are zero-based body-line indices within the named machine block, as used by measure-cells.py. Full selected instructions are in frame-cells.json. Cell ids refer to the final packed layout.

| Cell | Offset | Accesses | First store | Last load |
| --- | --- | --- | --- | --- |
| 100 | -808 | 7 | bb.0 index 29 | bb.190594 index 2 |
| 99 | -800 | 10 | bb.0 index 27 | bb.195083 index 5 |
| 98 | -792 | 12 | bb.190472 index 3, 32-bit | bb.195123 index 243, 64-bit |
| 97 | -784 | 13 | bb.0 index 25 | bb.195123 index 172 |
| 96 | -776 | 21 | bb.0 index 23 | bb.195123 index 208 |
| 95 | -768 | 17 | bb.188109 index 4, 64-bit | bb.195123 index 170, 32-bit |

The predecessor traced 99 simultaneously live original cells at bb.55666 and 29,279 stores. Its two snapshot proofs concern original cell 314 at bb.190480 index 3 and original cell 319 at bb.188127 index 3. The completed candidate's frame measurement above records the outcome after those reconstruction changes; it does not remeasure the predecessor's interference graph.

| Application | Named before | Named after | Retained application before | Retained application after |
| --- | --- | --- | --- | --- |
| Tetragon | 0/33 | 0/33 | 68/116 | 68/116 |
| Tracee | 0/19 | 0/19 | 132/165 | 132/165 |

Counts retain census25 and the xframe73 receipt. This task consumes the predecessor's one completed generation, starts zero new generations and performs zero loads. Requests post-ule59I and post-vH7E0H retain their earlier records.

Candidate commits 765b40e747, 3849fe12a4, a101414dc1, 9699135a15 and 76e3eae542 are saved under /workspaces/kprog-raw/worktrees-saved/kprog-xframe73-20261205T234020Z. wt.sh drop xframe73 removed the worktree. Compiler scratch under /var/tmp/kprog-tmp/xframe73 is removed after extracting the cell evidence. Raw bytecode, compressed machine IR, logs, measurements and source identities remain under /workspaces/kprog-raw/xframe73 and xframe74. No background job remains for this step.

Exact next step: restore the saved candidate commits in a fresh task worktree, trace the reaching definitions and width-dependent reads of final cell 98 (offset -792; 32-bit store at bb.190472 index 3 and 64-bit load at bb.195123 index 243), then cell 95 (offset -768), and implement a source-equivalent lifetime reduction only where the full-width value is preserved. Generate post-0s9h2j from that source and compare it with the object recorded here. A changed object with rounded chain at most 512 bytes proceeds to vindex claim and one standard checker load; a larger chain receives its measured frame record.
