# Cilium stack-pointer reload verification

post-JQno3I and post-lDNzGx are accepted by the stock per-program verifier after one fresh generation and one load each. Each load processed 120941 instructions with stack depth 424. Each retained baseline was refused at B2892 with `R2 invalid mem access 'scalar'`, 43623 processed instructions and stack depth 440.

Generation used clean source b9bd2aa78af800c68c2a2adcb03e7a06c788bb06, which includes the typed RSP-load correction f1204c09b0413a27c1fa8d799b6cd8852dec0db9. The verification-tool commit was c6db3ef927932077af2c9cbe7b9507c483d222f9. This session changed no production source. programs.tsv records both source and B hashes, baseline identities and fresh logs. source-identity.json retains generator and loader receipts and executable hashes. Raw files are under /workspaces/kprog-raw/xscalar4/.

Both requests use native object SHA-256 642431930bd949f4d7e218d5a6e8c273374ad5c413e5340dc0f6f34bae895c13. The retained native instruction evidence in ../xscalar3/native-stack-evidence.txt identifies P 0x7fc as bpf_map_lookup_elem, P 0x804 as the pointer spill to [RSP+0x38], P 0x11bc as its reload, and P 0x11c1 as TEST BYTE [RAX+8],0x5. The retained B2879 probe read made that reload scalar before the refusal at B2892. The landed RSP exclusion preserves the existing typed native-stack load.

| Scope | Application | Before accepted/refused | After accepted/refused | Fresh generations/loads |
|---|---|---|---|---|
| This session | Cilium | 0/2 | 2/0 | 2/2 |
| Selected 68, carrying xscalar3 receipts | Cilium | 1/16 | 3/14 | 2/2 |
| Selected 68, carrying xscalar3 receipts | OTel | 0/2 | 0/2 | 0/0 |
| Selected 68, carrying xscalar3 receipts | Tracee | 0/49 | 0/49 | 0/0 |
| Later 26 scalar-memory sites | Cilium | 1/11 | 3/9 | 2/2 |
| Later 26 scalar-memory sites | Tracee | 0/14 | 0/14 | 0/0 |

The two fresh requests had refused baselines; both gained acceptance. Other verdicts in the selected-68 counts are retained from xscalar3. Application-wide counts remain the coordinator census's responsibility.

Next: trace the pending store sites starting with post-EN3R8x at P 0x352, MOV DWORD [RSI+0x34],R13D (retained B1186, R6 scalar), then post-IwWAfa, post-MTQxi2 and post-PyuQ7G. Start with ../xscalar3/programs.tsv and /workspaces/kprog-raw/xscalar2/post-EN3R8x-context.txt, use vlog.py on each named baseline log, and trace the native address and nearby verifier state. Classify a native kernel store as P-side; preserve typed stack/map provenance for B-side translation defects and load newly generated affected programs once. No runtime process remains and this batch has no blocker.
