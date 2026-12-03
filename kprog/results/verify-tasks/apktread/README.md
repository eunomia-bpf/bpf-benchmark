# arm64 packet bounds through guarded native joins

Production commit: `60002b8890cffc74872e99031a23b27457820618` (+123/-17 lines in one generator file).
Generation base: `23007ceb92c81d914b765c099e0a86a55da82d32`.
Candidate run: `apktread/gen-v7`, 2026-12-03.
Verification implementation commit: `6c4b5270bcc0500b65222f9658f6ea9179fac8a0`.

| Application | Parent accepted | Candidate accepted | With P | Accepted lost |
|---|---:|---:|---:|---:|
| cilium | 15 | 16 | 27 | 0 |

| Request | Parent | Candidate |
|---|---|---|
| post-BBum6c | refused | accepted |
| post-1gxeTl | refused | refused |

All 27 candidate B objects were freshly generated with the task worktree's `kprog/verify/gen.py` and loaded once per request through `kprog/verify/verify_guest.py` in one Spark KVM guest. The guest completed with status 0. The affected request loaded first; the remaining 26 used two workers.

The matched parent comparison built all 27 parent B objects with the same headers, context kind and compiler stages. For 25 requests, allocated sections, their relocation targets, parsed BTF types, BTF relocations, function information and CO-RE records match the already loaded candidate program. Those 25 verdicts are reused by program equivalence. The two changed parent programs each received one stock-verifier load in a subsequent guest; both were refused. `matched-verdicts.tsv` records the verdict origin and native/B/log digests. `parent-program-equivalence.json` records the comparison per request. Complete signatures and build commands remain in the raw directory.

| Historical run and change | Accepted | With P |
|---|---:|---:|
| `apacket/verdicts-v4`, `b8a65dd462` | 11 | 27 |
| `apktread/gen-v7`, production commit above | 16 | 27 |

The historical accepted-to-refused requests are `post-VZF03L`, `post-Z1F4cY` and `post-jWjzAG`. Their parent/candidate allocated sections, relocations and verifier type information match. Their candidate logs each record `R2 invalid mem access 'scalar'`. The historical verdict column remains in the ledger. The coordinator's census supplies counts for the combined master tree.

For `post-BBum6c`, native `0xac08` and `0xace0` load len/data_len. The following subtraction/comparison pairs establish a 34-byte head length. Both success paths from `0xac14` and `0xacec` reach the data reload at `0xac1c`; the second jumps back through `0xacf0`. The read at `0xac48` uses packet offset 22. In the linked proof object the guards are `0xc54` and `0xd2c`, with data reload `0xc5c` (relative to entry `0x9fc0`). The freshly built parent B was refused at B 6064 with offset 22 and range 0. The candidate was accepted with stack depth 456 and 9,946 instructions processed.

The entry-only matcher modeled the later native guards as scalar arithmetic followed by a fresh packet pointer. The change tracks context-register provenance through the native CFG and carries each existing native headlen bound through its successful path to the data reload. Every incoming edge to a shared reload must carry a recognized guard for that reload. Intervening native instructions retain their order.

This follows `kprog/docs/design.md` step 2: specialize the faithful interpreter to P, compile the resulting C into B, and submit B to the stock verifier. P, the checker and execution-side code are unchanged.

Validation retained 31 entry-matcher cases. This continuation passed 17 join/context cases, 4 render checks retaining every native label, and `git diff --check`. The pre-landing generator SHA-256 is `2f373c65fe90d9beb3a21b86da0a62822d5f0d826d6a3a78f45299c0c06360de`. The packet-bounds identity matched `source.txt` during the parent comparison. Other tasks' changes were incorporated by `wt.sh land`; generation and verdicts above name their original source base.

Raw data: `/workspaces/kprog-raw/apktread/`. `gen-v7/` holds candidate B and generation receipts; `verdicts-v7/` holds all 27 candidate verdicts/logs; `parent-gen/` holds parent B and equivalence records; and `parent-verdicts/` holds the two changed-parent loads. Guest output is retained in `affected-result-v7.tar.gz`, `application-result-v7.tar.gz` and `parent-result.tar.gz`. Earlier attempts retain their own records, including the initial parent context mismatch for `post-jOxaKb` corrected before the final comparison.

Next: the coordinator's all-program arm64 census on master and separate tasks for remaining refusals.
