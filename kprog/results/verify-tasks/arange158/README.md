# arange158: invariant scalar tag-transfer candidate outcomes

Candidate source: 908b00c94d7b4cb099edb16de25f5043cb2d68be followed by bcaed19543a64063bb2bc1a840138fd00f505da1. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403. Both candidate commits remain unlanded.

| Request | Generation | Recorded result |
| --- | --- | --- |
| post-3JT6pR | Compiler allocation error | No B emitted |
| post-7d0EC6 | Compiler allocation error | No B emitted |
| post-fSeJSO | Generated | Refused at B60197; processed 16,777,217; stack 480 bytes |
| post-pzCbRM | Generated | Reuses the same canonical B and context refusal |

Generation2 completed with exit 1. For post-3JT6pR and post-7d0EC6, the command records report return code 1 with `LLVM ERROR: out of memory` and `Allocation failed` under the required per-generation-process 6 GiB bound. Each generation log and metadata remain under /workspaces/kprog-raw/arange157/gen2/.

Both emitted objects differ from their prior retained objects. Their executable/data/type canonical forms match each other (`bsame.py`: same 3da388af7a8df01868e037625ac510e6386b3bddb3a979761ba2ef30a6b253b2); each has a 480-byte rounded frame chain. The prior post-pzCbRM object was recovered from its retained acensus2/batch140-input.tar.gz archive for comparison.

The predecessor had completed the first post-fSeJSO load in phase arange157-003. Its collector selected gen instead of gen2 and stopped before adding the verdict. This task corrected that collection path, checked the existing result archive identities, and indexed the existing refusal. No guest load was started in arange158. Both final index lookups return 0 (retained); post-pzCbRM reuses the cross-request match. The completed arange157 claim is released.

The checker stops at B60197, `w1 >>= 3`, with 16,777,217 processed instructions against limit 16,777,216 and stack depth 480. BTF line information places this instruction in the copy-trip setup at generated line 45814, `if (!__a64_copy_trips) __a64_copy_trips = 1;`. The instruction evidence records the final analyzed location; it does not assert that this instruction alone accounts for the processing count. The supplied fbeb27cf07 refusal at B15418 stays recorded separately.

Counts before -> after: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 census 264/349 -> 264/349. No census run occurred.

Both worktrees were saved and dropped before their TTL. Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-arange157-20261207T004414Z. This task has no background jobs.

Next step: restore the saved candidate in a new task worktree; narrow the shared tag-transfer macro to its original single-loop shape with only the implied alignment predicate removed. Validate transfer equivalence, generate the four still-refused requests under the per-process 6 GiB bound, compare retained objects, and load each different unindexed B once. The current step ends with the measured processing-limit instruction and generation-allocation outcomes recorded.
