# Typed object boundaries in arm64 source regions

Candidate `3450bfe859` passes pointers to separate typed private objects across source-region boundaries. Region-local copies and cleanup writeback retain values, original object addresses, and source control flow. This follows design.md compilation step 2: specialize the faithful interpreter to P, compile B, and submit B to the stock checker.

Restored candidates in the task worktree are `a9775ae086` (source-region lowering), `404502747b` (typed reconstructed aliases), and `0cf88781c9` (MemorySSA value numbering). They restore `d49293c65a`, `d3fa85d3f3`, and `9dbf5f49e3` on current master. Production remains unlanded until the named requests gain.

The native fixture matches 4096 executions, including private arrays, pointer identity, backward edges, early returns, and cleanup scopes. BTF, one entry, and one stack map are retained. The boundary uses addresses of individual typed objects instead of embedding all private objects in one aggregate. The complete named-request generation measures its effect.

Predecessor source `9dbf5f49e3` completed all four generations with errors:

| Request | Generation seconds | Peak process RSS KiB | Generation outcome | Final entry frame |
| --- | ---: | ---: | --- | --- |
| post-3JT6pR | 4265.3 | 6029288 | LLVM memory allocation failure in Greedy Register Allocator | unavailable |
| post-7d0EC6 | 4246.8 | 6028336 | LLVM memory allocation failure in Greedy Register Allocator | unavailable |
| post-fSeJSO | 3582.4 | 6253540 | Python MemoryError | unavailable |
| post-pzCbRM | 3212.5 | 6259828 | Python MemoryError | unavailable |

Whole-function O2 took 254.9, 251.3, 95.2, and 88.0 seconds respectively. Largest event intervals were 63.515, 63.047, 17.685, and 16.872 seconds after LazyValueAnalysis events. These are pass-manager event intervals, not exclusive pass times.

For post-fSeJSO and post-pzCbRM, both before-MIR and ordered-MIR retain objects 1536 B (id414), 216 B (id411), 88 B (id413), and 16 B (id412). Their stackSize fields are zero before final frame layout. These object sizes are not final machine frames. No final object or instruction index exists for these generation errors. Earlier B at `c605af121e` retains its separate verdict: entry frame 2104 B, refusal at B1 / R10-1808 after two processed instructions.

Predecessor `generation.rc` is 1; pipeline-state is loads-submitted with jobs=[]; there are no collected verdict files, checker logs, or remote workers. Eight available generation/driver logs were summarized with vlog.py and retained at `/workspaces/kprog-raw/arange168/predecessor-vlog.txt`. Collector 1399676 was stopped. The arange167 worktree was saved and dropped at 11:57:27Z; all commits, profiles, machine headers, and logs remain retained.

Counts before → current: named Tetragon 0/4 → 0/4; supplied Tetragon cohort 0/17 → 0/17; supplied Tracee cohort 1/6 → 1/6; supplied arm64 264/349 → 264/349. No new checker verdict, landing, or census line yet.

The four named requests have no retained acceptance in the shared verdict index. New generation uses candidate `3450bfe859`, at most three processes on CPUs8–19, each limited to 6 GiB virtual memory. The 16 GiB Spark guests run outside this generation limit. Raw results are written to `/workspaces/kprog-raw/arange168/`. The pipeline compares using bsame.py; a same result or retained verdict stops loading. A changed object is claimed once; reserved permits its first load, retained and busy skip. Each first load is collected into the shared index, with the candidate and verification source identities recorded.

## Continuation

Generation PID1501002, observer1501003, collector1501004 (port19968), postprocessing1501005 started about11:59Z. The transfer address was read as10.42.1.20. Remote directories are `/home/yunwei37/kprog-verify/arange168-load`; relay requests arange168-2/3 are created only after generation when there are reserved objects to load. No requests have been submitted yet.

Initial generation deadlines are about13:59Z; the queued fourth request starts when a generation slot frees. Based on the predecessor, collection may complete about13:55Z. Continue by14:20Z even if generation is incomplete. The arange168 worktree was created11:57Z: land or save/drop target14:27Z, hard TTL14:57Z. Read the actual completion files rather than rerunning generation, comparisons, claims, or loads.

Exact next step: read generation.rc, pipeline-state.json, after-generation.log, candidate-comparison.json, machine-headers, profiles, and collected *-verdicts.json once. Summarize each checker log with coordinator/tools/vlog.py. Resolve busy keys by lookup only. If any named request gains, run `wt.sh land arange168`, record the landed source identity and census line, and stop collector1501004 after collection and remote worker.done. With jobs=[] no remote worker is expected. Otherwise preserve the measured frame/pass evidence and save/drop this worktree; reduce the measured remaining object or stage in the next task.

The current blocker is unfinished generation and its first-verdict pipeline. No final frame for candidate3450bfe859 is available yet.
