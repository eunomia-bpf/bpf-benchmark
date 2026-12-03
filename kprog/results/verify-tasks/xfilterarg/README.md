# Tetragon auxiliary-frame task

The two assigned requests remain refused. Targeted acceptance is 0/2 before and 0/2 after the latest completed candidate, gen8. Production changes landed: 0. The candidate application census was not run: neither target gained acceptance. The task's application request set contains 117 requests in 22 input groups; it is retained in `/workspaces/kprog-raw/xfilterarg/application.tsv`.

| Request | Assigned historical B write | gen8 direct frame | gen8 verdict | B instruction | Processed instructions |
|---|---:|---:|---|---:|---:|
| post-0s9h2j | -656 | 336 bytes | refused, processed-instruction limit | 133683 | 16777217 |
| post-5K7kE9 | -784 | 336 bytes | refused, processed-instruction limit | 133716 | 16777217 |

The assigned historical offsets are recorded by `kprog/results/verify-fix-20261202/vfscalar21/README.md`. A separate retained scalar20 run records initial writes -528 and -536 for these requests. Each run keeps its own result. The gen8 first refusal for each request is `BPF program is too large. Processed 16777217 insn` against the unchanged limit 16777216.

## Candidate and checks

The candidate narrows auxiliary cells for unspecified pushes, keeps finite stack-offset alternatives across backedges with conservative widening, carries agreed stack-offset and scalar-tag facts into B, and retains disjoint auxiliary cells across memory intrinsics. Gen4 and gen5 reached unresolved return dispatches. Gen6 and gen8 reached the stock processed-instruction limit. `completed-verdicts.tsv` records each completed load's first refusal, B index, processed instructions, frame, source revision, patch identity and B identity. Each newly generated B was loaded once.

Generator base: `e9d0bfd40b5b840144b41f04541f06d8fba139a6`. Completed loads used `kprog/verify` at `6c4b5270bcc0500b65222f9658f6ea9179fac8a0`; the recorded load-tool hashes match before and after each run. Native proof-object hashes match across gen4, gen5, gen6 and gen8 for each target. The stock checker, native P and timing paths are unchanged.

Retained host checks: 36 memory-intrinsic destination-byte and disjoint-cell cases, 875 existing memory-intrinsic cross-check cases, and the existing stack-cell tag fixture pass. Their outputs are retained under the raw run directory. `callmem-return-followup.txt` separately records a destination-return representation observation from the initial broader fixture.

The inherited gen9 trial selected O2 for B generation. Its two compiler processes were still running when the inherited task reached its planned 2.5-hour window. The task process tree was stopped before dropping the worktree; `generation9-stop.json` records that event. Gen9 produced no B object and has no verifier verdict. This continuation performed no additional verifier loads.

## Handoff

Classification: generated-B frame pressure reduced to 336 bytes; generated-B verifier complexity remains unresolved. P-side refusal is not established. Next work is to reduce B state exploration while preserving P's types, ranges and behavior, then check newly generated B for both targets and the rest of Tetragon. The coordinator census records all-program impact.

The worktree candidate was preserved and dropped without landing. Final patch SHA-256: `0fc9290545dba06bd7e4a8bb72df4992a8e1a624ab1852e28b69df310d3f69b4`. `wt.sh drop xfilterarg` saves the candidate under `/workspaces/kprog-raw/worktrees-saved/`; the exact saved path is recorded in `/workspaces/kprog-raw/xfilterarg/worktree-drop.log`. Raw records, individual trial patches, B objects, logs and checks: `/workspaces/kprog-raw/xfilterarg`.
