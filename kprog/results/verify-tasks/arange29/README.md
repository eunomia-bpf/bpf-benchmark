# Accepted arm64 module-load translation

Tracee post-DtnFwf: accepted/refused 0/1 before, 1/0 after. Other applications: zero generation and zero loads. Accepted source: 16185d51100ff72857d52335c7a1b886d07def27.

| Batch | Source | Verdict | Stack | Processed |
| --- | --- | --- | --- | --- |
| restored | a5aadd2662 | same as arange28 batch-002; retained refusal, zero loads | 424 B | 16777217 |
| batch-001 | 1ae6c15210 | refused at B17741: stack offset -536 | 512 B reached, generated maximum 552 B | 23735 |
| batch-002 | d44053e104 | refused at B26820: processing limit | 472 B | 16777217 |
| batch-003 | 16185d5110 | accepted | 504 B | 9073723 |

Each distinct new B received one first-load claim, one Spark KVM load and one durable verdict-index record. The restored B reused its bsame.py-matched retained refusal. Each new tag layout passed 9301760 tag isolation cases across capacities 1..512 and tags 0..12. Native proof objects are byte-identical to arange28 batch-002. P and the stock checker are unchanged.

The first twenty native stack tags occupy independent whole words; later complete tags remain paired. Restored copy handling preserves native exits, registers, bytes and flags. Design sentence followed: a faithful ISA interpreter specialized to the target program turns safety into ordinary abstract interpretation. The execution side remains link-time optimization.

The arange28 batch-002 verdict was recovered and indexed without a reload; receipt commit f2afe19f014f9ba933ddff59d01feba9bef15345. B23927 maps to P0x1e28 cmp x25,x8 and P0x1e2c b.eq, following the P0x1e1c load named by its nearby debug location. mapping.md and the retained instruction windows preserve the evidence.

Raw B, logs, contexts, manifests, metadata and index records: /workspaces/kprog-raw/arange29/. Load source trees are the listed commits. Each batch manifest identifies the guest script and verify-b binary; verify-b SHA256: 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c. Spark host spark-9773 shut down its task guest with driver.rc=0. No background jobs or outstanding claims remain.
