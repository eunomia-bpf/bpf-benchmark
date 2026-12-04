# Arm64 copy exits and bounded non-stack fill continuation

The active cohort is Tracee post-TNNfTY, vfs_writev_magic_return. Acceptance remains 0/1 before and 0/1 after. Tetragon has zero active requests, generations and loads in this continuation; its prior application verdicts remain recorded in their receipts.

| B source | Outcome | Refusing B | Processed | Frame |
| --- | --- | ---: | ---: | --- |
| 8fbc949f38, inherited aframe48 load | refused, processing limit | 49053 | 16777217 | 480+0 |
| f518e31a60 | refused, processing limit | 54498 | 16777217 | 480+0 |
| 45b95e7691 | refused, processing limit | 56549 | 16777217 | 480+0 |
| 864cc229af | same B as 45b95e7691, retained refusal, zero loads | 56549 | 16777217 | 480+0 |

This session generated three candidates and loaded two changed B once each. bsame.py compared each candidate to its immediate retained predecessor. Each changed B used vindex lookup/claim/add; the identical last B reused its indexed verdict. Verification-tool source is 42fcceacadeccb063f960d8a1beeaca6b036c403; context files retain the verify-b identity.

f518e31a60 restores the native copy bound on nonzero-byte exits. 45b95e7691 represents early-zero and bound exits separately, including zero-length copies and the exact bound-exit subtraction flags. Each passed 327680 count/value/memory/read-sequence comparisons. 864cc229af preserves private-stack scalar state for fills whose native layout must-proves a non-stack destination; the identical stores, extent and helper clobbers passed 289344 differential cases. It generated unchanged B.

Production delta from the inherited 8fbc949f38 is two files, 10 added and 6 removed lines. The full inherited candidate chain and these three commits remain unlanded. wt.sh saved and dropped aframe48 at /workspaces/kprog-raw/worktrees-saved/kprog-aframe48-20261204T182256Z. candidate.patch preserves the complete production diff; evidence.tar.gz retains B, generation/context records, load logs, native source-label positions and differential checks. programs.json binds every verdict to its B source. No P-side semantic cause is established.

No generation or load remains pending. Generation PIDs 157647, 169037 and 181000 ended with status zero. The retained Spark1 guest shut down after batch-003; its driver ended with status zero and its verification container is absent.
