# arm64 Tetragon release interval frame experiment

Completed the frame-cause alternative for the sixteen named requests. Tetragon named cohort: 0/16 accepted before and 0/16 after, with sixteen retained refused observations in programs.tsv. Application-wide counts remain with the coordinator census. This task made zero checker loads and zero claims.

Saved production commits, unlanded:
- 36cb783896: Specialize arm64 helper stack position from reaching source states (reapplied a48b988f9f; +45/-2).
- 87833873ad: Compute dynamic arm64 release predicates at each byte operation (+15/-3).
- 3ba0bd7e91: Keep both arm64 release interval bounds local to byte operations (+6/-4).

Cumulative production diff: three files, +63/-6. The candidates follow the faithful ISA interpreter sentence at kprog/docs/design.md:105. Their changes retain the existing source byte updates, full pointers and release intervals. The first experiment localizes the upper-bound comparison at each byte/tag operation. The second localizes the lower-bound comparison as well.

| Request | Retained 4e8bb405a5 frame | 87833873ad frame | 3ba0bd7e91 frame | Executable comparisons |
| --- | ---: | ---: | ---: | --- |
| post-BZEDvA | 664 B | 688 B | 688 B | first differs; second same as first |
| post-JJoagQ | 664 B | 688 B | 688 B | first differs; second same as first |

Four successful generations produced two distinct representative B objects. generation-records.json names each source commit and object. bsame.py compared the first candidate against the retained 4e8bb405a5 object, then compared the second against the most recent first-candidate object. frame-comparison*.json retains the results. Both candidates exceed 512 B and received no new checker verdict. Existing refused verdicts stay associated with their earlier objects.

The deepest four-byte copies are slot 515 from slot 480 for post-JJoagQ and slot 520 from slot 468 for post-BZEDvA, at -688. Each object has twenty accesses at that deepest offset. Each representative's first two copied-store sites has 248 reaching assignments: 176 assign 1 and 72 assign 0. reaching-values.json records every analyzed target separately; full reaching-definition records are /workspaces/kprog-raw/atetframe5/reaching-flag-origins-{JJoagQ,BZEDvA}.json. frame-origins*.json records the machine stores and their native helper source locations. The second candidate has the same executable B and same deepest slots as the first.

Validation: git diff --check, four successful representative generations, executable-section frame scans, bsame.py comparisons, LLVM post-frame layout and source-location/reaching-store attribution. The first analysis driver used an obsolete path for the origin step; the path was corrected and origins.py completed successfully. No tests were added. No performance run occurred. No new-load verification-tool commit applies because no B was loaded.

Next implementation step: start from saved 36cb783896 and reduce the Boolean values carried through merges into the helper release operations, using the existing source SP values to reconstruct the interval predicate at its use. Start with kprog/arm64/micro-prog/generate_micro_sim_proofs.py, kprog/arm64/arm64_sim_local_bpf.h and kprog/verifier_shaping.py. Use this receipt's exact scalar-copy/reaching-store evidence and /var/tmp/kprog-tmp/atetframe5/local2-captured/ (generated C, bitcode and ordered/post-frame MIR) to trace the predicate merges around helper PCs 0x1444 / 0x1494. The per-byte bound barriers did not obtain a fitting frame. Generate the two representatives for a changed lowering and compare with the most recent retained objects; proceed through the shared claim/load/add protocol only for a changed fitting object, then continue the other fourteen requests after representative gains.

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe5-20261204T194102Z. Raw objects, logs and analysis scripts: /workspaces/kprog-raw/atetframe5/. No production candidate landed. Background jobs: none. Blocker: both representative frames exceed 512 B; no named acceptance gain.
