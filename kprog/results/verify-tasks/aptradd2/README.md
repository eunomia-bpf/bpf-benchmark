# arm64 Tracee arena address cohort

| Scope | Baseline accepted | Candidate accepted | Recorded refused | Generation errors |
|---|---:|---:|---:|---:|
| Tracee, 44 named requests | 0 / 44 | 4 / 44 | 37 | 3 |

Baseline: `kprog/results/verify-baseline-arm64-20261202/head/` and `../aptradd/programs.tsv`.
Tracee's baseline application census is 62 accepted / 154 requests with P; 15 requests have no P.
The candidate application census was not run.
`programs.tsv` records all named requests, verdicts, first diagnostics, B indices, processed instructions, P offsets and B hashes.
The recorded refusal for `post-TtXbCt` reports `No space left on device`, with 1535121 processed instructions and no specific checker reason retained.
Three generation records report `LLVM ERROR: out of memory` under the inherited 4 GiB address-space limit: `post-pG39bL`, `post-pweIsT`, and `post-rLjXt6`.

Generator base: `eecf69fbc472c7a9a77463d76ad9468e11b806bf`.
Verification source commit: `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`.
The evidence archive records the verification script, loader and guest-kernel identities for every batch.
Each generated B was loaded once in this run; all input P hashes match their retained identities.
The candidate is +3/-1 production lines in `kprog/arm64/arm64_sim_local_bpf.h`; its SHA-256 is `6c5d596163054f6c683551ea6fbcd16a143bed055b0e4bd1465bc6766d84a344`.
It applies the existing address-opacity operation to the arena base before adding the existing index, inside the existing provenance branch.
Design sentence: `kprog/docs/design.md`, faithful interpreter, “不插任何检查的纯翻译器”.

The first later range refusal, `post-1P8iCQ`, is B-side information loss: P bounds the index at 27899, giving a maximum write end of 28041 in a 32536-byte map; B retains the 16-bit upper bound 65535.
For `post-3rjXmg`, P initializes a terminating zero within 16 stack bytes before scanning; B loses that byte-value fact.
For `post-BiOXhs`, P writes writable ELF `.bss` at section 7 + 18, while the captured map has flags 1024; the mutability conflict requires separate attribution.
Other later refusal categories and per-request evidence are retained in `evidence.tar.gz`.

Production commit: none. The tested `candidate.patch` is preserved here and in the task's saved worktree record.
The generation memory failures block complete named-cohort and application checks required for landing.
`wt.sh drop aptradd2` saved and removed the inherited worktree; its exact saved path is in `worktree-drop.txt` inside the archive.
Plain worktree commits are authorized by the current task instructions; the earlier commit-helper mismatch is resolved by those instructions.
Next: complete the three missing B builds within the allocated resources, resolve the retained load diagnostic, then perform the application checks and land the address candidate when the landing criteria hold.
Raw B objects, proof objects and transport records: `/workspaces/kprog-raw/aptradd2/`.
