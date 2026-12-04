Snapshot 2026-12-04, task xframe42. The per-web possible-bit and width-fact step completed.

Named-cohort retained counts from xframe41 receipt 8df8b6e308: Tetragon 0/36 -> 0/36; Tracee 0/19 -> 0/19. Zero stock-checker loads, zero new acceptances, zero production changes landed. Earlier verdicts remain with their B and source commits. Other named requests keep their existing frame-cause evidence; only post-MtIuQx and post-6yvtCV were used for offline allocation probes.

Candidate f039dda27d, Prioritize wide private frame cells during storage coloring, is saved and unlanded at /workspaces/kprog-raw/worktrees-saved/kprog-xframe42-20261204T182630Z. Its parent is 5e097ae778. The candidate carries forward cd5893478a's compact definition-web analysis and representative lifetimes, then changes the coloring order to descending cell size followed by interference degree. Production diff: 164 insertions, 47 deletions in two files; 163 insertions and 46 deletions carry forward the earlier candidate. The new coloring change is one insertion and one deletion. No test code is committed. The worktree was dropped after all allocation jobs finished.

Raw scripts, logs, objects and compressed MIR: /workspaces/kprog-raw/xframe42/. evidence.json retains script hashes, input hashes, nineteen compressed MIR snapshots, seven object hashes and bsame comparisons against each pilot's xframe41 32-bit object. These are offline probes over the retained xframe39 baseline MIR, not gen.py requests or checker verdicts. All seven objects compare different against that retained comparator. The signed Tracee object compares separately with the same-input allocation below.

Offline frame measurements (bytes):
| Facts and allocation | Tracee post-MtIuQx | Tetragon post-6yvtCV |
| --- | ---: | ---: |
| Unsigned width upper bounds, split definitions | 736 | 1192 |
| Possible-set-bit masks, split definitions | 936 | compiler exit 1, frame exceeds 4096 B |
| Possible-set-bit masks, original definitions | 628 | 720 |
| Possible-set-bit masks, wide cells colored first | 936 | compiler exit 1, frame exceeds 4096 B |
| Signed width plus unsigned masks | 936 | same input MIR, retained allocation |
| Signed width including subtraction and negation | same input MIR, retained allocation | same input MIR, retained allocation |

There were nine backend allocation attempts: seven objects and two compiler exits with frame-limit diagnostics. The wrapper completion files report orchestration completion; backend status is recorded separately in *.exit and evidence.json. No program with a frame above 512 B was submitted to the stock checker. No vindex claim was issued.

The possible-bit analysis propagates constants, copies, direct private-cell loads/stores, AND/OR/XOR, shifts and conservative addition bounds over the original machine graph. Predecessor states join by bitwise union; helper implicit definitions remove register facts. Store-site facts are attributed to the split definition webs. It proves 854 Tracee webs and 19655 Tetragon webs fit at most four bytes, compared with 658 and 10142 from width upper bounds: 196 and 9513 additional webs. The unsigned widths select respectively 849/1/4 and 19652/1/2 webs at 1/2/4 bytes. Signed-width propagation through arithmetic right shift and bitwise chains, then through subtraction and negation, produced the same narrowed input MIR for both pilots. The later identical inputs reuse the existing allocation without recompilation.

Both the original and all-access-width pressure scans retain their own records. The complete scan includes halfword accesses. The split-mask Tracee graph has 607 B at block 44306 (75 eight-byte cells, three byte cells, one four-byte cell); Tetragon has 712 B at block 336224 (89 eight-byte cells). The JSON pressure records retain the exact cell ids. These are properties of the analysis graph.

Validation: 220000 unsigned-bound checks, 220000 possible-bit checks, 165000 signed-bound checks and 195000 signed/subtraction checks pass. The sixteen-path definition-web fixture and thirty-two-path storage fixture pass, preserving read and volatile-operation sequences. Syntax compilation and git diff --check pass. Maximum measured analysis/allocation RSS was 3865424 KiB. Source programs, kernel, standard checker and performance settings retain their existing versions. No timing run occurred.

Exact next step: continue the remaining-wide-cell representation problem at the recorded pressure blocks. Start with raw width-masks.py, width-signed2.py, post-*-masks.json, post-*-masks-weighted-pressure-complete.json, the compressed *-masks-weighted.mir.gz snapshots and candidate f039dda27d's reuse_frame_storage. Derive the conditional facts at tag-guarded uses, or another faithful representation for the listed wide cells; the current unconditional possible-bit and signed-width analyses are complete. Adapt the scripts' import/output paths to the next task worktree. Continue offline measurement before gen.py; a fitting faithful pilot then needs generation from its own worktree, bsame comparison, vindex claim/add and its first stock-checker load. Land on gain.

Blocker: the smallest measured pilot frames are 628 B and 720 B, above 512 B. All background jobs completed. No PID remains to resume. Compiler intermediates are compressed on the PVC; the task worktree is removed.
