# Cilium store-pointer reload verification

post-EN3R8x, post-IwWAfa, post-MTQxi2 and post-PyuQ7G are accepted by the stock per-program verifier after one fresh generation and one load each. Generation used clean source 8057f7356d2db4a8a41edbfcddecb10fa30836e2, which includes the typed native-stack reload correction f1204c09b0413a27c1fa8d799b6cd8852dec0db9. Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. This session changed no production source.

| Request | Before B / processed / stack | After processed / stack |
|---|---|---|
| post-EN3R8x | B1186 / 2601 / 168 | 26713 / 184 |
| post-IwWAfa | B1425 / 10485 / 272 | 26281 / 304 |
| post-MTQxi2 | B1186 / 2601 / 168 | 26713 / 184 |
| post-PyuQ7G | B3081 / 9944 / 288 | 33010 / 296 |

The first three baselines reported R6 invalid mem access scalar; post-PyuQ7G reported R1 invalid mem access scalar. Baseline verifier excerpts retain the pointer reload, probe-read return and refusing store. The native destinations originate from map lookups and stack spills:

- post-EN3R8x and post-MTQxi2: P 0x2f looks up cilium_tail_call_buffer4, P 0xb8 transfers RAX to RSI, P 0x155 spills RSI to [RSP+0x10], P 0x326 or 0x33b reloads it, and P 0x352 stores DWORD [RSI+0x34]. B1131 used a probe read for that stack reload before B1186's refusal.
- post-IwWAfa: P 0x23d looks up cilium_tail_call_buffer4. P 0x312 or 0x31b branches with that RAX to P 0xf10 or 0xf34, spilling to [RSP+0x30]. P 0xf51 reloads RCX and P 0xf67 stores DWORD [RCX+4]. B1299 used a probe read for the reload before B1425's refusal.
- post-PyuQ7G: P 0xe57 calls bpf_map_lookup_elem, P 0xe84 spills RAX to [RSP+0x38], P 0xf48 reloads it and P 0xf4d stores DWORD [RAX+0x20]. B2997 used a probe read for the reload before B3081's refusal.

These are B-side pointer-propagation sites. The landed correction retains the existing typed native-stack load. P and the checker are unchanged. Native instruction excerpts are in native-store-evidence.txt. programs.tsv records source/B/log hashes, before and after verdicts and tool identity. Raw output: /workspaces/kprog-raw/xscalar5/.

| Scope | Application | Before accepted/refused | After accepted/refused | Fresh generations/loads |
|---|---|---|---|---|
| This batch | Cilium | 0/4 | 4/0 | 4/4 |
| Selected 68, carrying xscalar3 and xscalar4 | Cilium | 3/14 | 7/10 | 4/4 |
| Selected 68, carrying xscalar3 | OTel | 0/2 | 0/2 | 0/0 |
| Selected 68, carrying xscalar3 | Tracee | 0/49 | 0/49 | 0/0 |
| Later 26 scalar-memory sites | Cilium | 3/9 | 7/5 | 4/4 |
| Later 26 scalar-memory sites | Tracee | 0/14 | 0/14 | 0/0 |

All four selected baselines were refused and all four fresh loads accepted. The other selected-68 verdicts are carried from predecessor receipts. Application-wide counts come from the coordinator census. Each new B was generated and loaded once. Generation and load exit codes are zero; verification source hashes match the recorded worktree files. No runtime job remains.

Next: one fresh generation and one stock load each for post-RfQgIX, post-cMnunJ, post-ep3Uok, post-TztHQI and post-ZKqgCu using current master. These are the five remaining later-scalar Cilium stores. Start with ../xscalar3/programs.tsv, this receipt's native-store-evidence.txt and /workspaces/kprog-raw/verify-separate-20261201/requests.tsv. No blocker remains for that batch.
