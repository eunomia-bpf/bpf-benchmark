# arange159: single-loop tag-transfer generation

Candidate source: 5f58291573. The saved 908b00c94d and bcaed19543 lowering changes were restored on 4dcc20ad27, then tag transfer was returned to its original single-loop shape. Only the implied first-iteration or aligned-word predicate was removed from that loop. The loop starts at offset zero and advances to each next eight-byte boundary; therefore the removed predicate holds at every iteration. All 2,433,024 transfer comparisons preserved tags, payloads, pointers and aliases. Both restored Python sources passed syntax checks.

Generation used three concurrent workers, each with a 6,291,456 KiB virtual-memory limit. Memory peaks below are sampled per process from /proc (VmHWM and VmPeak), rather than whole-worker totals. The predecessor recorded the same allocation ceiling and allocation errors for the first two requests, but retained no peak-memory measurement, so a numerical before/after peak difference is unavailable.

| Request | Previous generation | Single-loop generation | Peak RSS MiB | Peak virtual MiB |
| --- | --- | --- | --- | --- |
| post-3JT6pR | error | error | 5665.2 | 6082.9 |
| post-7d0EC6 | error | error | 5663.4 | 6081.3 |
| post-fSeJSO | generated | generated | 5085.1 | 5649.3 |
| post-pzCbRM | generated | generated | 5084.1 | 5649.3 |

The two allocation errors persist. Their compiler command records retain `LLVM ERROR: out of memory` and `Allocation failed`, with no B emitted. Both other requests emitted different B from their retained prior objects, with rounded frame chains of 480 bytes. Their canonical B/context keys match each other. `vindex claim` reserved post-fSeJSO (exit 1); post-pzCbRM returned busy (exit 3), so it was skipped. One first load is scheduled in the fresh 16 GiB Spark1 guest phase arange159-003. Its input archive and identities remain under /workspaces/kprog-raw/arange159/. The guest driver was packaged from the candidate worktree; this receipt names the same 5f58291573 source commit for verification tools.

The load collector checks input, image, verifier binary, guest driver and result hashes, adds the first verdict to the shared index, and summarizes it with vlog.py. A processing-limit refusal schedules one direct whole-run instruction counter diagnostic, with the indexed verdict unchanged. The observer checks bytecode identity and records coverage and instruction/BTF correspondence. No next production change has been made.

Recorded acceptance counts before -> current: named Tetragon 0/4 -> 0/4 (first load pending); Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 census 264/349 -> 264/349. No census run. Candidate remains unlanded pending the first-load result; the two earlier processing-limit refusals remain attached to their prior B.

Next step: collect arange159-003, reuse its canonical verdict for post-pzCbRM with an index lookup, collect the direct whole-run observer if a processing-limit refusal occurs, and record its instruction evidence before changing source. If the named requests gain, restore candidate 5f58291573 in a task worktree on current master and land with wt.sh. Otherwise retain the allocation and instruction evidence and continue from the measured compiler allocation site or highest-visit native instruction. The task worktree is saved/dropped after input packaging. Background transport and result collection continue from /workspaces/kprog-raw/arange159/; live PIDs and output paths are in result.md.
