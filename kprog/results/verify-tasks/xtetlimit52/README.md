# xtetlimit52: measured indexed-store state domains

Tetragon named cohort: accepted 0/14 before and after; refused 14/14 before and after. The fourteen requests share one B. B generated at 0d5f46f04a retains its indexed refusal at B31921/P0x1d30 after 16,777,217 processed instructions, with a 504-byte frame rounded to 512 bytes. This task analyzed the completed xtetlimit51 diagnostic capture, whose analysis.exit is 0. It performed no capture, generation, ordinary load, new verdict or production change.

The capture contains the following local instruction observations. Each reported operand has one printed value at that instruction; repeated visits here do not show local operand-value splits.

| Instruction | Visits | Observation |
| --- | ---: | --- |
| B31917, B31918, B31919 | 0 | No instruction records in this captured window |
| B31920 | 539 | Loads fp-16 = 0x690069996969660 |
| B31921 | 539 | Loads r7 = 0xffffff0fffffffff; 538 printed result states |
| B31922 | 0 | Second slot of the two-slot immediate at B31921 |
| B31923 | 538 | r0 becomes 0x690060996969660 |
| B31924 | 538 | Stores that constant payload at fp-16 |
| B31925 | 538 | Stores zero at fp-104 |

analyze_splits.py initializes from printed full from/to states and applies subsequent instruction and branch register updates, excluding precision backtracking. It reconstructed 538 entry snapshots at B31920; the first of 539 visits precedes the first full-state record in the retained window. The reconstructed entries have R5=9 and fp-16=0x690069996969660 throughout. They contain 386 distinct printed snapshots with numeric scalar identifiers normalized. These are printed-state reconstructions, not complete checker-state serializations: unprinted invalidations, alias details and precision flags are not reconstructed. analysis-validation.json confirms all five predecessor local-domain rows and their visit counts match exactly.

The values differing in these reconstructed entries include:

| Field | Values or value domains | Counts |
| --- | --- | --- |
| R0 | 32; 0 | 360; 178 |
| R1 | 0; interval 0..1; 1 | 177; 181; 180 |
| R6 and fp-328 | 8; 4 | 360; 178 |
| R7 | 0xffffffff; 0xffffffff00000000 | 360; 178 |
| R9 | 96; 64 | 360; 178 |
| fp-80 and fp-464 | Same map value at offsets 24336; 24372 | 331; 207 |
| fp-104 before B31925 | 0x100000001; 0x100000000; 0x100000000..0x100000001; 0; 1; 0..1 | 117; 41; 42; 179; 78; 81 |
| fp-480 | 12; 8 | 486; 52 |

R3 and fp-96 range over combinations of bit 0 and bit 32: four constants, the four two-element domains with one bit open, and the four-element domain with both bits open. state-splits.json retains their exact printed domains and counts, plus all other differing fields (fp-8, fp-360, fp-392, fp-440). The local mask operands stay constant while surrounding scalar and address state varies. The capture measures these inherited distinctions; it does not establish that any single field alone accounts for the total processed count.

The eleven saved candidate commits were restored in a task worktree for source inspection. P0x1d30 has source indices 0,4,8,12, addressing offsets -216,-212,-208,-204 in cells 8/9. incoming_scalar_word excludes indexed operands and requires a source cell_tags fact of scalar for the complete old word. The incoming source cell_tags map at this instruction is empty. scalar_word_selection restricts numeric dispatch to possible cells but does not establish that complete-word fact. The observed scalar snapshots do not supply a proof for every source path. The task made no canonicalization from an absent source fact, so there was no candidate B to compare or claim/load and no freeze-opening change.

The measured instruction evidence and source-proof gap complete this diagnostic step. The restored stack was saved and the worktree removed: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit52-20261206T020921Z. Raw analysis, logs and scripts remain in /workspaces/kprog-raw/xtetlimit52/. The original capture remains at the path in capture-identity.json. No task jobs or compiler intermediates remain.

Next: trace the reaching full-word stores for native offsets -216 and -208 across the counted-loop edges; establish whether complete-word scalar facts survive the finite indexed partial writes. Extend the native source analysis only with those proven facts, then canonicalize eligible words, generate the named shared B, compare with bsame.py, and claim/load a different B once. The blocker is the absent complete-word source proof together with the retained processing-limit refusal.
