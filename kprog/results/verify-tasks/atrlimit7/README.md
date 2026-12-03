# Arm64 Tracee comparison candidate: function metadata refusal

Task atrlimit7 ported the retained continuation5 comparison candidate onto `d815781d6ce6bc5882a4b7d4bb56de33e2795c8d`, preserving master's power-of-two CS comparison lowering. The unlanded patch changes two production files, with 32 insertions and 6 deletions. `candidate.patch` retains the change. No production change landed.

## Per-program results

Baseline run `arm64_qemu_corpus_19700101_000002_713901`: the five-program exploration-limit group was 0/5 accepted. Among the two programs checked in this step, baseline acceptance was 0/2 and continuation7/small1 acceptance is 0/2. The other three programs received no new load in this step. Application-wide counts remain with the coordinator's master census.

| Request | Baseline | continuation5/small1 retained | continuation7/small1 fresh B | Processed |
|---|---|---|---|---:|
| post-1Pr8DN | refused, exploration limit | accepted, 9,471,587 processed | refused, function metadata mismatch | 0 |
| post-tEHD9B | refused, exploration limit | refused at B1363, 16,777,217 processed | refused, function metadata mismatch | 0 |
| post-BYpc61 | refused, exploration limit | no result in that phase | no new load | baseline 16,777,217 |
| post-JKA8lH | refused, exploration limit | no result in that phase | no new load | baseline 16,777,217 |
| post-xKDiTz | refused, exploration limit | no result in that phase | no new load | baseline 16,777,217 |

Each of the two fresh artifacts was submitted once, on spark-9773 with the existing arm64 kernel and root. Both first refusal messages are `number of funcs in func_info doesn't match number of subprogs`. The checker processed 0 instructions; no B instruction index was reported. The summary helper labels these logs accepted because it sees a processed-instruction line and does not recognize this refusal text; the loader JSON and first refusal establish their actual refused verdicts. The raw logs and JSON remain intact.

`source-validation.json` records the generation source, artifact hashes, and verification-tool identity. The loads used `verify_guest.py` from commit `8991e944c9c63730bac0b60e84d43ad8ffc7a415`, unchanged in the task. The copied verify-b SHA-256 was `9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e`; the Spark kernel SHA-256 was `0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265`.

## Diagnosis and validation

Both generated ELF objects contain a 336-byte `.text` section and one function-info record each for `.text` and `kprobe/trusted`. The program sections have 552,360 and 24,536 bytes respectively. The raw object byte scan found no call instructions already marked BPF_PSEUDO_CALL in either section; relocations were not resolved by this scan. This localizes the observed failure to function metadata/subprogram handling before exploration. It does not establish a native P defect or attribute a regression to a particular commit.

The comparison checks passed: 4,840 condition/NZCV cases, 145,920 shifted-bound/NZCV cases, 48 shifted-bound/incoming-edge cases, and 48 width/condition/incoming-edge cases. The width check retains current master's power-of-two CS exclusion. Generation initially stopped on omitted sparse-worktree dependencies; the task added existing `kinsn/module/include`, `kprog/formal/generated`, and `kprog/libnativeloader` to its sparse view, then generated successfully. Those initial errors and the successful attempt remain in separate output directories.

## Exact next step

Resolve the function-info/subprogram mismatch before continuing the exploration-limit change. Start from `continuation7/load-summary.json`, `source-validation.json`, `gen-compiled/*/trusted_arm64.bpf.o`, and `small1-verdicts/*.log.gz`, plus `kprog/libnativeloader/src/native_loader.cpp` and the existing verify-b source `kprog/verify/verify_b.cpp`. Inspect how the loader builds function-info records and appends or selects `.text` subprograms for these artifacts. The current header defines `arm64_sim_bpf_copy_scalar8` at line 209; commit `7781c68d58` introduced outlined byte-copy control flow. Their causal contribution remains to be established. Keep the stock checker unchanged.

After a relevant generator or verification-tool fix, generate new B from a new task worktree and load those new artifacts once. Port `continuation7/candidate.patch` only after preserving current master changes. Retained B are not reloaded for reconfirmation. Continue the three write-tail programs after checking the ownership of the inherited continuation3/4/5 generation processes; this task left those processes untouched.

Raw records: `/workspaces/kprog-raw/atrlimit/continuation7/`. This bounded step ended after one candidate was generated and loaded. The task worktree was dropped and its unlanded patch retained.
