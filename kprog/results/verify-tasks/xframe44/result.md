Snapshot 2026-12-04, task xframe44. The remaining-wide-cell must-equality and branch-equality fact step completed on the two named pilots.

Retained named-cohort acceptance counts from xframe43 receipts aacde3879a/b20396a2e7: Tracee 0/19 -> 0/19; Tetragon 0/36 -> 0/36. Zero new acceptances, zero stock-checker loads, zero vindex claims, zero production changes landed. Existing verdicts remain with their original B and source commits. The other named requests retain the frame-cause records cited by prompt.md and xframe28; this task generated no B for them.

Candidate b69e8c96824d, Recognize narrow private cells and implicit definitions in storage reuse, carries forward 810424a0b7 without additional production changes. It is saved and unlanded at /workspaces/kprog-raw/worktrees-saved/kprog-xframe44-20261204T191638Z. Its parent is 7fcb198b2e. The inherited production delta is 162 insertions and 47 deletions in verifier_shaping.py and verifier_range_shaping.h. No test code is committed. Ordinary worktree commit hooks and git diff --check passed. The worktree was dropped after offline jobs completed.

New offline implementation: equal-cells.py propagates pairwise must-equality among the peak-set direct eight-byte cells, physical registers and a zero token. Copies transfer equality; definitions clear it; predecessor joins intersect facts. Reads are forwarded only to a proven equal earlier cell or zero. Complete cells would be removed only after every read is forwarded. edge-cells.py also merges equality on the appropriate full-width JEQ/JNE-to-zero branch edge. It uses exact copies and zero comparisons; it introduces no runtime condition or refusal. Both implementations remain offline scripts in the raw directory.

| Offline measurement | Tracee post-MtIuQx | Tetragon post-6yvtCV |
| --- | ---: | ---: |
| Retained smallest frame | 628 B | 720 B |
| Must-equality candidate frame | 640 B | 720 B |
| Eligible tracked wide cells | 55 | 71 |
| Reads replaced by zero | 120 | 2329 |
| Reads forwarded to another cell | 0 | 0 |
| Complete cells removed | 0 | 0 |
| Equality-refining branch edges | 22173 | 21642 |
| Peak live storage after the change | 607 B | 712 B |
| Eight-byte cells at that peak | 75 | 89 |

Two backend allocations completed and produced the measured objects. Both compare different with each request's retained xframe38 object using bsame.py; neither was loaded because its frame exceeds 512 B. The branch-equality transformation produced byte-identical input MIR to the respective must-equality candidate. Its two allocation jobs were stopped after that identity was established; they produced no completed objects or verdicts. Only the two completed objects contribute frame measurements. measurements.json retains their comparator paths and results.

The peak locations remain Tracee block 95596 and Tetragon block 336224. Tracee also has three byte cells and one four-byte cell. These pressure scans describe the current machine liveness graph. They are not lower bounds on every faithful representation. The complete JSON cell lists and raw logs are retained.

Validation: 20000 randomized straight-line executions compare transformed and original register results; two branch fixtures check equality-edge refinement and loss of that fact at the join. All passed. The highest recorded allocation RSS is 3923644 KiB. Source programs, the kernel, the standard checker and performance settings were unchanged; no timing run occurred.

The additional tag-pairs.py scan records code associations for 45 Tracee and 62 Tetragon peak cells. These associations are starting points, not proven tag/value invariants. Tracee cell 8349 pairs principally with tag-word cells 660/1237 at nibble 1; Tetragon cell 299 pairs principally with tag-word cell 13643 at nibble 7. Each cell can associate with different definition-web ids of a tag word. The JSON records retain all associations and sample blocks.

Raw scripts, logs, objects and facts: /workspaces/kprog-raw/xframe44/. Four compressed MIR snapshots preserve both transformed input and reused allocation input for both pilots; evidence.json records their hashes, every raw artifact hash and the exact compiler-intermediate cleanup. Branch-refined input is identical to the preserved must-equality input. No raw result or log was removed. All background processes completed or were stopped as documented; no PID remains to resume.

Exact next step: implement predicate-qualified private-cell lifetimes rather than another unconditional width or equality pass. Start from the saved b69e8c96824d candidate's reuse_frame_storage, raw equal-cells.py, edge-cells.py, tag-pairs.py, post-*-tag-pairs.json, post-*-equal-pressure-complete.json and the four compressed MIR snapshots. First prove the matching tag/representative relation over every store and use for Tracee cell 8349 (tag nibble 1) and Tetragon cell 299 (tag nibble 7), including the tag word's different definition webs. Only then use that predicate in the interference graph or remove an unobservable read. Current must-equality and full-width zero-branch facts are complete for this step and add no cell-to-cell forwarding. Measure both pilots offline after that change. A fitting faithful pilot then proceeds through its own worktree gen.py, retained-B comparison, vindex claim/add and one standard-checker load; land on gain.

Blocker: the measured frames remain 640/720 B and retained minima remain 628/720 B, all above 512 B. No production change landed.
