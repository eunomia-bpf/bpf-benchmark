Snapshot 2026-12-04, task xframe43. Conditional branch facts and shifted private-cell representation were implemented and measured offline.

Retained named-cohort counts from xframe42 receipt 71552d2813: Tracee 0/19 -> 0/19; Tetragon 0/36 -> 0/36. Zero new acceptances, zero stock-checker loads, zero vindex claims, zero production changes landed. Earlier verdicts remain attached to their retained B and source commits. Only post-MtIuQx and post-6yvtCV were used for allocation probes; other named requests retain the preceding frame-cause records.

Candidate 810424a0b7, Recognize narrow private cells and implicit register definitions in storage reuse, is saved and unlanded at /workspaces/kprog-raw/worktrees-saved/kprog-xframe43-20261204T184948Z. Its parent is 8380c54701. It carries forward f039dda27d's compact definition webs and private representative lifetimes, then includes halfword accesses, implicit full-register definitions on narrow loads, exact full-store widths, and interference-degree coloring. The production delta against its parent is 162 insertions and 47 deletions in two files; against f039dda27d it is six insertions and eight deletions in verifier_shaping.py. Shifted-cell narrowing remains an offline probe, outside this production candidate.

Raw scripts, logs, objects, analysis facts and compressed MIR are in /workspaces/kprog-raw/xframe43/. evidence.json records hashes and source-MIR hashes. Twenty-one MIR snapshots are retained. These are offline allocations over the retained xframe39 baseline and xframe41 definition-web MIR, rather than gen.py requests. They carry no stock-checker verdicts.

Offline frame measurements (bytes):
| Probe | Tracee post-MtIuQx | Tetragon post-6yvtCV |
| --- | ---: | ---: |
| Predecessor smallest retained frame | 628 | 720 |
| Branch-edge mask facts; inherited matcher/coloring | 936 | backend exit 1, frame exceeds 4096 B |
| Shifted values; original narrow-access matcher | backend exit 1, frame exceeds 4096 B | backend exit 1, frame exceeds 4096 B |
| Shifted values; halfword matcher without implicit definitions | backend exit 1, frame exceeds 4096 B | backend exit 1, frame exceeds 4096 B |
| Shifted values; halfword and implicit-definition matcher; degree order | 640 | 720 |
| Same representation and matcher; wide-first order | 640 | 720 |

Ten backend allocations completed: five objects and five exits with frame-limit diagnostics. Each object compares different against its retained xframe38 comparator with bsame.py. For each pilot, degree-order and wide-first objects compare same to each other. A preliminary halfword probe was stopped after correcting its generated word-boundary expression; it produced no object. All logs remain retained.

The branch analysis refines 107504 Tracee edges and 148892 Tetragon edges using equality and unsigned bounds, including local direct-load aliases. The resulting narrowed MIR is byte-identical to each pilot's xframe42 narrowed MIR: no additional cells narrow. Their selected byte/halfword/word counts remain 849/1/4 and 19652/1/2.

The shifted representation uses a proven zero-bit suffix: store value >> k in one, two or four bytes and restore value << k after loading. Only direct cells whose register stores mark the source killed are eligible, so the store-side shift preserves every subsequent register use. It narrows 4216 Tracee cells (1064/1059/2093 at 1/2/4 bytes) and 13519 Tetragon cells (3722/3077/6720). The access matcher now recognizes the implicit full-register definitions emitted on narrow loads. The resulting complete pressure scans remain 607 B at Tracee block 95596 (75 eight-byte cells, three byte cells, one word) and 712 B at Tetragon block 336224 (89 eight-byte cells). These are liveness-graph measurements, not a lower bound on every possible implementation. JSON records retain all cell ids.

Validation: 425640 shifted-value roundtrips, 240000 unsigned edge-bound checks and sixteen storage lifetime fixtures pass. Fixtures cover byte/halfword/word/doubleword cells, overlapping and disjoint lifetimes, and optional implicit definitions. Syntax compilation and git diff --check pass. Peak allocation RSS was 3878860 KiB. Source programs, kernel and standard checker were not changed; no timing runs occurred.

Exact next step: continue on the 75 and 89 eight-byte live-cell sets in post-*-shifted-half3-pressure-complete.json. Start from width-edges.py, shift-cells.py, storage-function.py, the compressed shifted-half3 MIR and saved candidate 810424a0b7. Attribute the remaining cells to guarded representative reads and derive relational facts or conditional lifetimes that preserve their full values. The completed local branch-mask and zero-suffix representation steps do not reduce the recorded peak live sets. Measure both pilots offline after the next change; only a fitting faithful pilot proceeds through its own worktree gen.py, retained-B comparison, vindex claim/add and first stock-checker load. Land on gain.

Blocker: the new smallest measured frames are 640 B and 720 B; predecessor minima remain 628 B and 720 B. Every frame remains above 512 B. All background jobs completed, compressed intermediates are retained, no PID remains to resume, and the worktree was dropped.

Closeout resource observation: after removing this task's twenty-one compiler MIR intermediates, df -BG / reported 97 GB available on the Workspace overlay, below COMMON.md's 120 GB floor. Compressed snapshots and raw records remain on the PVC. The coordinator needs to resolve the workspace-wide free-space condition before further generation. This task has no remaining background processes.
