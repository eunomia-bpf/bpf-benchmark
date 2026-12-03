# Tracee arm64 upper-byte range attribution

This step diagnoses two retained map-range refusals and consumes a snapshot of the inherited generation/load run. It changes zero production lines and performs zero new loads. The inherited jobs continue in the clean `aptradd5` worktree.

| Tracee named cohort | Accepted | Refused | Generation error | Pending generation | Pending load |
|---|---:|---:|---:|---:|---:|
| Previous receipt, aptradd6 | 0 | 24 | 1 | 18 | 1 |
| Snapshot, 2026-12-03 04:01:56 UTC | 0 | 26 | 5 | 13 | 0 |

The 26 first refusals comprise 22 B physical-frame writes, two map-range refusals, and two processed-instruction limits. `programs.tsv` names all 44 requests and records status, first refusal, B index, processed instructions and P/B/log hashes. The five generation failures remain separate from checker verdicts; retained compiler receipts report allocation failures under 4 GiB. Each generated B has one inherited load. The original full-application census remains 62 accepted / 154 Tracee requests with P, plus 15 without P; this step performs no application census.

The inherited generator base is `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`. Verification sources are `7af777daa2130dff6b77289e410a0e3e1cdbb473` for gen.py, `8991e944c9c63730bac0b60e84d43ad8ffc7a415` for verify_guest.py, and `270188eed92fbcc3152e253a90ba61b86371f2b1` for verify_b.cpp. `snapshot.json` preserves source and loader identities. These are results of the inherited source, rather than a census of later master.

| Request | First refusal | Processed instructions | Native-P evidence |
|---|---|---:|---|
| post-7wxpvs | B59274, map write maximum offset 65672, size 1 | 14034 | Entry +0x11b8 loads a halfword; +0x11bc extracts bits 8..31; +0x11c4/+0x11c8 compares the extracted value with 124 and branches above it. +0x11d4 writes one byte at index +137. |
| post-HV0meE | B67192, map write maximum offset 65672, size 1 | 713199 | Entry +0xbe0 loads a halfword; +0xbe4 extracts bits 8..15; +0xbe8/+0xbec compares the extracted value with 124 and branches above it. +0xbf8 writes one byte at index +137. |

For both stores, P's unsigned 16-bit index has upper byte at most 124, so the index is at most `(124 + 1) * 256 - 1 = 31999`. The exclusive write end is 32137, within the 32536-byte map. The retained checker states constrain a shifted or masked copy but retain the original index upper bound of 65535. The first B refusal therefore identifies lost relational range information, rather than an out-of-bounds P store at these sites. This attribution concerns the first refused store; later instructions remain unchecked.

`range-attribution.json` records independent B ELF decoding of both byte stores. `evidence.tar.gz` retains native disassembly windows, generated-source correspondence, checker register/branch windows, all loaded verdict logs, generation records, compiler failure receipts and the receipt scripts. `verifier-summary.tsv` contains one summary per retained checker log.

Current range lowering at `7781c68d5869b526b48467520eb0ab2d18a4bc53` handles an adjacent LSR/UBFX before CMP when the extracted width reaches bit 31. These P sites require separate handling: post-7wxpvs has an intervening load of x22 between UBFX and CMP; post-HV0meE extracts only eight bits after a halfword load. The present pattern does not match either form. No candidate was generated in this step.

Next: consume the existing run under `/workspaces/kprog-raw/aptradd2/aptradd5/` without duplicate loads. Preserve `/var/tmp/kprog-worktrees/kprog-aptradd5` until its processes finish; its reaper threshold is 06:02 UTC. Coordinate the 22 physical-frame cases with aframe. For the two range cases, start from the P and checker windows in this receipt and the CMP/UBFX lowering in `kprog/arm64/micro-prog/generate_micro_sim_proofs.py` around `range_source`, plus `ARM64_SIM_A64_CMP_LSR32` in `kprog/arm64/arm64_sim_local_bpf.h`. Extend range propagation only where native def-use and incoming-edge evidence proves the equivalent existing comparison. Generate fresh B from the changed source and check these requests plus the four earlier candidate acceptances; the coordinator census supplies application counts. The stock checker stays unchanged.
