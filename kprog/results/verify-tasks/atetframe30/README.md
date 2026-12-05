# arm64 Tetragon byte-provenance measurement closeout

Tetragon named cohort: 0/16 before, 0/16 after. Production commits: zero. Other applications were outside this task. The atetframe29 generation finished with wrapper exit status 0; both individual compilations returned 0. This task completed the requested comparison and disposition step. No generation, checker load, or verdict-index claim was issued here.

| Request | Frame before | Frame after | Rounded frame | Instructions | bsame.py |
| --- | ---: | ---: | ---: | ---: | --- |
| post-BZEDvA | 680 B | 680 B | 704 B | 504,496 | same |
| post-JJoagQ | 680 B | 680 B | 704 B | 503,419 | same |

The comparisons used atetframe28/measure-bytes/{BZEDvA,JJoagQ}.bpf.o and atetframe29/measure/{BZEDvA,JJoagQ}.bpf.o under /workspaces/kprog-raw. Executable sections, relocations, maps/data and BTF types match according to coordinator/tools/bsame.py. Comparisons and object paths are in comparisons.json. The candidate is the unlanded patch based on 87bb8de7b7, preserved in kprog/results/verify-tasks/atetframe29/candidate-full.patch. These objects have measurements, and this task adds no checker verdict. Existing verdicts remain attached to their objects and source commits.

The byte-provenance prepass reports 50/46 rewritten reads and zero composite reconstructions. The following recomputation reports 7,176/8,014 rewritten reads, 498/487 removed stores, and zero whole slots removed. The total rewritten-read counts, 7,226/8,060, equal the atetframe28 byte-liveness experiment. Both final instruction counts and executable comparisons also match that experiment. The measured result is operation redistribution between the two passes, with no complete-slot or frame reduction. The partial_writes field in measurements.json is the predecessor's placeholder and is not a measured store count.

Instruction evidence identifies partial writes of bytes [0,4), with bytes [4,8) untouched. post-BZEDvA first examples include bb.503 line 18: STW32 killed $w3, %stack.460, 0; bb.503 line 22: STW32 killed $w3, %stack.459, 0; and bb.880 line 377: STW32 killed $w1, %stack.461, 0. post-JJoagQ examples include bb.488 line 18: STW32 killed $w3, %stack.456, 0; bb.488 line 22: STW32 killed $w3, %stack.454, 0; and bb.865 line 381: STW32 killed $w1, %stack.455, 0. All twelve retained examples and the measured store counts are in instruction-evidence.json. The new prepass accounts for these byte boundaries without eliminating any complete slot.

The preceding peak audit records 21,497 remaining reads across 21 copy-group slots for post-BZEDvA and 20,832 across 22 slots for post-JJoagQ (atetframe28/peak-read-summary.json). It also records the original volatile-input value and incoming r1 saves with surviving reads. Those values retain their semantics. Further frame reduction requires eliminating a whole live slot or shortening the measured overlapping lifetimes; the tested byte-provenance prepass alone does neither.

As required by atetframe29/result.md, the experiment was saved and dropped after neither frame fell. wt.sh drop atetframe29 archived the 320-line unlanded production diff at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe29-20261205T175359Z/uncommitted.patch and removed the worktree. No production change was committed or landed. No experiment process remains to resume. Raw measurement logs, comparisons, patch digest and drop receipt are in /workspaces/kprog-raw/atetframe30/. This receipt contains result data only; no tests or configuration were added.
