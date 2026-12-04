Snapshot 2026-12-04, task xframe41. The named compact-web step completed.

Named-cohort retained counts from xframe40 receipt ef5060e80d: Tetragon 0/36 -> 0/36; Tracee 0/19 -> 0/19. Four offline objects, zero loads, zero new acceptances, zero production changes landed. Earlier verdicts remain with their original B and source commits. Other named requests keep their frame-cause evidence in xframe28, xaddrtet, xscalarmem11 and xhelpertet receipts; this session did not regenerate them.

Saved candidate commits (the worktree started at 33afff5734):
- 39dd10a81c Expose private representative lifetimes to scalar optimization (reapplies 4b6859dace).
- ded8d86c67 Split complete private frame definitions into independent use webs (reapplies e537c2211d).
- 756189dc28 Remove unread nonvolatile private definition webs (reapplies 9154ee07da).
- cd5893478a Compact private frame lifetime analysis and preserve volatile definitions (48 production lines added, 46 removed).
Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-xframe41-20261204T175931Z/. Worktree dropped after all jobs completed. Raw scripts, logs, objects and compressed MIR: /workspaces/kprog-raw/xframe31/xframe41/. No background job remains.

Implementation: sparse live-in sets replace per-block expanded-cell bit vectors; interference remains bit-packed. Live-out sets are reconstructed from successors. Reads without a complete reaching definition keep distinct storage. Direct private volatile definitions are split into use webs while every volatile operation remains in place, including unread stores. Width variants preserve volatile memory annotations. Width proofs are attributed from original-graph store sites to the web cells before storage reuse.

Offline measurements:
| Request | Width proof | Maximum frame access | Reused cells | Peak reuse RSS (KiB) |
| --- | --- | --- | --- | --- |
| Tracee post-MtIuQx | 8 bit | 688 B | 8292 | 2674856 |
| Tracee post-MtIuQx | 32 bit | 688 B | 8290 | 2672088 |
| Tetragon post-6yvtCV | 8 bit | 1184 B | 45194 | 5966820 |
| Tetragon post-6yvtCV | 32 bit | 2120 B | 45192 | 3865244 |

Tetragon's expanded 45,529 additional cells completed below the 6,000,000 KiB virtual-memory limit. The final candidate reconstructs live-out; the first three objects used the equivalent cached-live-out analysis variant. evidence.json records both source hashes and cached-liveout.patch reconstructs that variant from cd5893478a. Inputs are the retained xframe39 baseline MIR; these are offline allocation probes, not gen.py requests or checker verdicts. All four objects compare different against xframe38 retained baselines and against the latest available xframe40 candidate for each pilot (see evidence.json). All exceed 512 B, so no vindex claim or stock-checker load was issued.

Validation: the 16-path definition-web fixture passes. The 32-path storage fixture preserves reads and volatile operation/value/width sequences across branches and loops, including mixed-width writes, an initial undefined read and an unread volatile store. Syntax compilation and git diff --check pass. Splitting preserves the exact normalized volatile sequence: Tracee 264724 operations; Tetragon 637368. Each narrowed variant retains that operation count, and compaction preserves its exact normalized volatile sequence. Six compressed MIR snapshots and their source hashes are retained in evidence.json.

Pressure evidence on the compact 8-bit variants: Tracee block 44306 has 619 B live including the current access (77 eight-byte cells, three one-byte cells); Tetragon has 712 B (89 eight-byte cells). These are properties of this analysis graph. Raw *-pressure.json records the exact block and cell ids. tracee-wide-origins.json records lexical nearest-definition categories, not a reaching-definition proof; AND_rr, AND_ri and LDD are the largest categories.

Exact next step: improve the value representation or static width facts for the remaining wide cells at the recorded pressure blocks, before another allocation attempt. Start from cd5893478a, kprog/verifier_shaping.py split_frame_webs/reuse_frame_storage, raw width-webs.py, tracee-wide-origins.json, *-pressure.json and mir-snapshots/post-*-meta-u8-reused.mir.gz. In particular, derive per-web known-zero bits or intervals through the mask-producing AND/OR and copy chains on the original graph, and attribute those facts to web store sites. Keep every volatile operation and its value semantics. Generate with the new task worktree's gen.py only once a faithful fitting pilot exists; compare B, then vindex claim/add and one stock-checker load per changed B; land on gain.

Blockers: current pilot frames remain above 512 B. Source programs, kernel, standard checker and performance settings are unchanged. No timing run occurred.
