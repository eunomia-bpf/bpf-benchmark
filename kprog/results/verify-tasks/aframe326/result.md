aframe326: packed tag words narrowed; per-request generation running.

Candidate commit: 0bbfe45d2a Narrow arm64 packed tag words while retaining native values (production and focused fixtures; unlanded). Restored a9f19c6664 and 3fce29ab4b on current master with clean three-way application.

Counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications are outside this task's scope.

The 88 B __a64_stack_tag allocation has eleven independent words, each carrying at most eight four-bit tags. The candidate uses 32-bit aliasing accesses and four-byte strides, reducing the representation to 44 B. Dedicated address/context/link cells remain independent; cached entry numeric SP and native values are retained. Saved aframe324 IR has 2,329 direct allocation references spanning IR lines 54..127250. No storage-liveness sharing was introduced.

Validation: 576 writes and 20,736 reads preserve all 36 tag slots; 4,096 packed scalar-invalidation cases pass; the existing 32-input final-projection fixture preserves results and observable memory effects. These are compiler checks, not performance runs.

Retained verdict: ba172398b5 B refused at B98937 / P+0x1430 after 9,229 processed instructions (R2 scalar where a pointer is expected). aframe324's a9f19c6664 plus 3fce29ab4b B has a 528 B frame / 544 B rounded chain and stayed unloaded. Both remain recorded.

Background: detached driver PID 1918615, started about 2026-12-07 19:04 UTC; expected generation completion about 19:20 UTC. Worktree /var/tmp/kprog-worktrees/kprog-aframe326 (created about 18:58 UTC, TTL ends about 21:58 UTC). Raw output /workspaces/kprog-raw/aframe326/, generation.log, new-frames.log, comparison.txt, generated-checks.json, completion.json. Generation alone has a 6 GiB virtual-memory limit on CPUs 8-19. No load or new claim has run at receipt creation.

The driver measures frames, compares against aframe324 B with bsame.py, and records chains above 512 B unloaded before saving/dropping the worktree. For an in-limit changed B it claims once; retained or busy claims skip the load. An exit-1 claim packages a Spark1 16 GiB guest load and dispatches aframe326-001.sh. The transfer address was refreshed to 10.42.1.20:41926. A server PID, if started, is written to server.pid and completion.json. The load runs outside the generation memory limit.

Exact next step: read completion.json when driver 1918615 ends. For an over-limit chain, inspect new-frames.log and reduce the measured remaining allocations/spills while retaining the cached numeric SP; preserve this candidate by hash. For a dispatched load, collect aframe326-000-result.tar.gz with collect.py, which records the verdict with vindex add and summarizes with vlog.py. Map the first refusal to P using the generated source. Land aframe326 with wt.sh land only on a named-request gain; otherwise commit the new verdict next to the retained refusal and save/drop the worktree. Reuse a same-B/indexed verdict without reloading. No session waits for the running job.
