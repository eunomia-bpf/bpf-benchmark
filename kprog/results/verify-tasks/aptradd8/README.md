# Tracee narrow-slice incoming-edge attribution

This step completes the native control-flow diagnosis for two retained range refusals. It changes zero production lines and performs zero fresh loads. The existing generation and load jobs continue in the unchanged aptradd5 worktree.

| Tracee, 44 named requests | Accepted | Refused | Generation error | Pending generation | Pending load |
|---|---:|---:|---:|---:|---:|
| Previous receipt, 2026-12-03 04:01:56 UTC | 0 | 26 | 5 | 13 | 0 |
| This snapshot, 2026-12-03 04:09:24 UTC | 0 | 29 | 7 | 8 | 0 |

The 29 first refusals comprise 23 physical BPF-frame writes, four processed-instruction limits and two map-range refusals. These remain results of generator commit 0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07. They are separate from the retained full-application census of 62 accepted / 154 Tracee requests with P, plus 15 without P; this step performs no application census. programs.tsv records every request and its hashes. verifier-summary.tsv records one checker summary per retained log.

Verification source commits are 7af777daa2130dff6b77289e410a0e3e1cdbb473 for gen.py, 8991e944c9c63730bac0b60e84d43ad8ffc7a415 for verify_guest.py, and 270188eed92fbcc3152e253a90ba61b86371f2b1 for verify_b.cpp. snapshot.json preserves the loader and source hashes.

## Native incoming edges change the required range translation

For post-7wxpvs, the linked-P window at +0x11b8..+0x11d4 loads W8 with LDRH, extracts X8 bits 8..31 into X9, loads X22 from stack, compares W9 with 124 and branches above it before the byte store. The intervening load leaves W8 and W9 unchanged. The direct, indirect, address-taken and return-edge audit finds no entry into the slice-through-branch interval. The existing matcher misses the independent X22 load. Retained B59274 refuses the byte store with maximum map offset 65672 and 14034 processed instructions.

For post-HV0meE, the LDRH at +0xbe0 is not the only definition reaching the narrow UBFX at +0xbe4. Four native edges enter UBFX directly: +0xb44, +0xb74, +0xba0 and +0xccc. The +0xba0 edge follows "add w8, w0, w8" and "add w8, w8, #5", then STRH of W8; STRH leaves W8 itself unchanged. Consequently the adjacent halfword load alone does not establish a 16-bit source on every incoming edge. The retained B state immediately before B67184 gives the original scalar maximum 0x11004. This is the checker's bound, rather than evidence that every value within it is reachable. Retained B67192 refuses the byte store with maximum map offset 65672 and 713199 processed instructions.

The relevant native sequence is "ubfx w9, w8, #8, #8; cmp w9, #124; b.hi ...", followed on fallthrough by "add x8, x20, w8, uxth". Its range fact is on W8 & 65535. It is semantically equivalent to the existing unsigned branch expressed as "(W8 & 65535) > 31999". A comparison of the full W8 with 31999 would change the branch for W8=65536: the native slice is zero, while the full-register comparison is true. The incoming-edge audit therefore rules out extending this case by assuming the immediately preceding LDRH dominates the slice.

On the successful edge, the low 16-bit index is at most 31999, so the byte store at offset 137 ends at 32137 within the 32536-byte map. This refines the earlier attribution: the bounded index is the UXTH projection, not necessarily the complete W8. Both first refusals remain loss of B range information. Later instructions remain unchecked.

range-cfg-attribution.json identifies the linked-P instructions and every incoming edge, including an adjacent full-width slice at +0xb1c which the current matcher already recognizes. evidence.tar.gz preserves the audit script, short native and checker windows, generation-error records and inherited job/source identities.

## Exact next step

Consume the remaining inherited generation/load results under /workspaces/kprog-raw/aptradd2/aptradd5/. Keep the existing worktree until those jobs finish; it was created at 03:02 UTC and has a 06:02 UTC reaper threshold.

Then extend range_source in kprog/arm64/micro-prog/generate_micro_sim_proofs.py and ARM64_SIM_A64_CMP_LSR32 in kprog/arm64/arm64_sim_local_bpf.h to express the existing slice comparison with its source mask. For the two observed forms the masks are 0xffffffff and 0xffff. Keep CMP flags and the original register value, and establish that intervening instructions preserve the source and slice registers and that every entry at the comparison executes the defining slice. Slice-entry edges are part of the native CFG; they do not establish domination by an earlier load. The independent X22 load is the other observed form to cover.

Generate fresh B from that changed worktree for post-7wxpvs and post-HV0meE and check the four earlier candidate acceptances. Land with wt.sh land aptradd5 when the named problem gains with nothing accepted lost; the coordinator census supplies application counts. The physical-frame cases remain with aframe. No production patch has been applied or landed in this step.
