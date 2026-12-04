# x86 Tetragon frame regression

Snapshot 2026-12-04T02:16:24.590181+00:00. The fourteen named Tetragon requests retain their accepted e38ac0620c B and its verdict. Their later B in the 0040Z census has fourteen refusals. This receipt compares those artifacts separately. The native P bytes are identical across the fourteen requests; native-P-sha256.json records every request input.

| Application | Selected | Before accepted | Before refused | Candidate accepted | Candidate refused | Candidate pending |
|---|---:|---:|---:|---:|---:|---:|
| bcc | 1 | 1 | 0 | 1 | 0 | 0 |
| cilium | 0 | 0 | 0 | 0 | 0 | 0 |
| katran | 1 | 1 | 0 | 1 | 0 | 0 |
| otel | 0 | 0 | 0 | 0 | 0 | 0 |
| tetragon | 14 | 0 | 14 | 14 | 0 | 0 |
| tracee | 0 | 0 | 0 | 0 | 0 | 0 |

Before selects the named later-generation Tetragon refusals and the retained BCC/Katran compatibility acceptances. Candidate counts describe the RSP-only change. Application-wide counts remain with the coordinator census.

The newly generated task-base representative uses 1312 frame bytes and is refused at B7, an initial write to stack -520, after 8 processed instructions. Source 5703027559 generates a 384-byte frame and receives acceptance after 2875811 processed instructions. Source 29ac320f1b generates the same checker-relevant B as 5703027559 and retains that verdict. Source 0dfb182f74 generates a 1232-byte frame and is refused at B9, an initial write at -536, after 10 processed instructions. points.json and the per-point source snapshots identify the source and compiler binaries. The 525ca3f722 intermediate frame declarations total 2572 bytes.

Adjacent introducing pair: pending; generation and first-verdict work continues in final-driver.py.
Production commit: fc31a604cf26d4e1335420136170b84e1d8d72f5. Landing: pending.

The candidate preserves ordinary C entry-base addition for the known RSP read arm. Other registers retain their existing tag-arm addition. planned-rsp-affine.patch is the complete production-code proposal. It changes one operation representation and adds one explanatory comment; its dated freeze-open record follows when applied. Design basis: kprog/docs/design.md specializes the faithful ISA interpreter to P and compiles B for the stock verifier. The checker, native P and timing paths receive no source changes.

Each generated B is compared with bsame.py. Equal accepted B retain acceptance. A different B/context uses vindex claim before its first load and add afterward. Load identity files name the actual verification utility commit and binary/kernel hashes. This task has 8 completed physical checker logs; vlog-summary.tsv is the first view of each and verifier-logs/ preserves the complete compressed output.

The first midpoint generation attempt records a missing intermediate path after an accidental duplicate controller shared its scratch directory. Its generation-error record stays under 52be35a0105c07a928e62e85adc6c55461049dc6/interrupted-generation. The duplicate processes were stopped. Later source points use serial source restoration, with byte hashes in source snapshots. No timing run occurred.
