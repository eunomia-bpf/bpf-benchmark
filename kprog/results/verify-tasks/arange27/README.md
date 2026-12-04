# Native byte-copy interval lowering

Tracee post-DtnFwf: 0/1 -> 0/1 accepted. Only this still-refused continuation request was generated. Every distinct B received one indexed first load; each verdict remains attached to its B and source commit. Stack depth was 312 B in every load.

The candidates omit a redundant packed count on full-copy exits, use the native iterator extent directly, and recognize zero-counter initialization across an independent move. The intervening move remains at its original position. The entry recognizer checks counter aliases and external entries. Design conformance follows kprog/docs/design.md:526-528, mapping native pointer semantics one-to-one to the existing checked pointer operations.

Validation: 98,304 differential cases for each helper candidate; 131,072 address-wrap, low-address, read-failure and extent cases; six entry-recognition cases. Production diff: 46 added, 21 removed lines across two files. Generation and verification tool source is pinned in each generation receipt. Raw objects, context and full load logs remain under /workspaces/kprog-raw/arange27/.

| Batch | Source commit | Verdict | B | Closest P | Processed | Max states | Total states | Peak states |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| batch-001 | deefc577be | refused | 28254 | 0x2840 | 16777217 | 124 | 1515799 | 13578 |
| batch-002 | a74fa69f09 | refused | 22258 | 0xdac | 16777217 | 104 | 1533467 | 13465 |
| batch-003 | 28f3dc30fb | refused | 7888 | 0x3578 | 16777217 | 100 | 1636574 | 12577 |

Batch-001 instruction mapping uses the batch-002 generated source: both candidates have identical generator text and byte-identical native proof objects, with changes confined to the included helper header. Batch-003 has its own saved generated-source excerpts. Native inputs remain unchanged.
