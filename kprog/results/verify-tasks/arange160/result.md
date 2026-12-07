arange160: counters collected; corrected source-region candidate committed; final generation is running.

Production candidate commits (unlanded):
4bc334354d Partition source regions before interpreter expansion
f5452f6900 Preserve grouped declarations in source regions
2fe955e751 Retain cloned labels across source region boundaries

Whole-run counters at 5f58291573: 16777217 visits, sequence 0..16777216, zero gaps, zero overruns/drops. The observer retains status_ok=false and coverage_ok=false because probe removal failed after collection (printf I/O error). No diagnostic or first verifier load was repeated. Existing B44157 refusal remains indexed.
Top source regions: P0x1680 byte load 3519418 visits; P0x16d4 halfword load 1812097; P0x1684 byte store 1656291. Evidence and original flags/logs are in kprog/results/verify-tasks/arange160/.

Implemented frontend source-region compilation before macro expansion, retaining typed shared captures, inlining and canonical storage. Actual named inputs exposed grouped declarations and cloned-label edges; both are fixed. Final fixture matches 4096 executions and retains BTF, one entry and one stack map. Stopped superseded own generation/scheduler/server processes after recording their incomplete progress. Their errors and logs remain under /workspaces/kprog-raw/arange160/.

Final source is 2fe955e751, worktree /var/tmp/kprog-worktrees/kprog-arange160. Raw output /workspaces/kprog-raw/arange160/final/. Running jobs:
- generation PID 911815; generation.log, generation.rc and gen/*/gen.json; per-stage compiler logs post-*-measurements.jsonl
- pipeline PID 911816; pipeline.log, pipeline.error if any, candidate-comparison.json, load-records.json, jobs.json; schedules Spark relay arange160-1.sh/arange160-2.sh after comparison and claims
- HTTP collector PID 911814, http://10.42.1.20:19960/; load-server.log. Its input packages and result archives remain in final/. Keep it running for upload. Guest source/binary/image and archive identities are checked before vindex add.
Expected completion: generation around 02:35 UTC, relay/loads around 02:45 UTC if compilation completes; these are estimates. No guest is under the generation memory limit. Each changed B with a reserved claim gets one load; retained or busy claims stop. The collector runs vlog.py and indexes each first verdict. No new full-run observer is queued.

Counts before -> current: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 census 264/349 -> 264/349. No new complete final B or verdict at receipt time; no landing yet.

Exact next step: inspect final/generation.rc and final/post-*-measurements.jsonl. Let the already-running comparison/claim/load pipeline collect changed B once, then read candidate-comparison.json and arange160-00N-verdicts.json/vlog.txt; do not start another generation or another load of retained B. If final generation stops, retain the exact compiler instruction/stage evidence. When named requests gain, run bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land arange160 and commit final verdict receipts with csub/commit.sh; otherwise save/drop with wt.sh drop arange160. Finish by 04:33 UTC, before the 05:03:49 UTC worktree lifetime. If the reaper removes it, commits remain in the object store.

Blocker: final compilation and first verdicts are pending. The largest measured processing region is P0x1680; its current indexed B has no acceptance. No later candidate verdict is inferred from partial frontend resource measurements.
