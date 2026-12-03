# x86 map-offset group: per-program records

The named group contains 94 requests refused by baseline tool 5645855f3c with unbounded-minimum arithmetic involving a map-value pointer. The counts below cover this group. Full-application counts belong to the coordinator census.

New B generation uses snapshot c44616c3546439a569a4f9fc50bf92744dd3d2c9. The task adds zero production lines and zero test lines. That snapshot already contains the mainline range/type changes including e38ac0620c, afcf5a6317 and 8719a02b79.

| Application | Requests | Baseline accepted | New accepted | New refused | Pending new load |
|---|---:|---:|---:|---:|---:|
| otel | 5 | 0 | 4 | 1 | 0 |
| tracee | 53 | 0 | 0 | 53 | 0 |
| tetragon | 36 | 0 | 0 | 4 | 32 |

62 new per-program stock-verifier loads are recorded. Their first diagnostics are retained independently of the baseline diagnostic. 0 of these new loads retain the original unbounded-minimum diagnostic.

The 17 Tetragon acceptances recorded at e38ac0620c remain historical records. A request without a new load has no inferred new verdict; preservation of all historical acceptances is pending. Three predecessor OTel acceptances at 503e80373d also remain separate records.

## Instruction and type facts

Native instruction byte windows for 56 requests were checked against their input ELF objects: 53 Tracee, one OTel and two Tetragon. The facts include address formation from ordinary map contents and use of a helper whose stock kernel return type is RET_INTEGER. Each record identifies the request, native object hash, section, instruction PCs and bytes. Proof-object byte matches are recorded where available.

These native facts are separate from the actual first verifier refusal. They do not assign every later refusal to the recorded native access. Source-location mappings are retained where captured generated source exists. P and the checker have zero changes.

## Provenance and continuation

programs.tsv gives one compact row per request with the verdict, first refusal, B instruction index and processed-instruction count when loaded. programs.json binds input hashes, generation source, B/proof hashes, verification-tool revision and native instruction evidence. logs.tar.gz retains baseline/new logs and provenance.

Generation used at most two processes. Each new verdict comes from one per-program load; existing verdicts were skipped. Load receipts name the actual shared verification-tool revision and verify its file hash before and after each batch. The load entry script belongs to the task snapshot. Map shapes come from the baseline inner-shapes records.

Design: kprog/docs/design.md, compilation step 2, specializes the faithful ISA interpreter to P and submits B to the stock verifier. The native instruction bytes remain the input bytes. The task performed zero timing runs.

The continued worktree was created at 2026-12-03 00:14:44 UTC and reaches its three-hour lifetime at 03:14:44 UTC. Generation cannot complete all remaining requests within that lifetime. Task-owned processes were stopped for worktree closeout, and completed raw output remains on the PVC. The unchanged worktree was dropped.

Continue the 32 requests in pending-requests.tsv in the next task worktree. Generate B from that task snapshot and load each new B once. The per-request first-diagnostic groups identify the subsequent refusal classes.

Raw output: /workspaces/kprog-raw/xumin/.
