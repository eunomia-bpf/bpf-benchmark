# Arm64 copy cursor interval continuation

Candidate e9533aa91ebbb0607c36f02ad53cef50a283f714 generated both representatives. bsame.py reported different for both; vindex claim reserved each bytecode and each received one arm64 stock-checker load in a separate 16 GiB guest. Both returned refused at B12459 with 16,777,217 processed instructions. The prior efa34f327a verdicts remain recorded at B16120 after 4,563,795 instructions.

Named cohort counts, accepted/refused: Tetragon 0/15 before and 0/15 after; Tracee 0/6 before and 0/6 after. The two loaded representatives are Tetragon requests post-3JT6pR and post-7d0EC6. The remaining nineteen were not regenerated because neither representative gained acceptance. No production change landed.

The stopping instruction reloads fp-320 after the 16-bit read fallback at arm64_sim_local_bpf.h:1407; DWARF v5 file indices are used in source-neighbors.json. Both normal loads report max_states_per_insn=43, total_states=387458 and peak_states=667331. instruction-evidence.json and refusing-instruction.txt retain the measured instruction and counts.

The additional state capture is diagnostic only. Its 4 GiB guest ended with verify-b terminated for memory exhaustion; diagnostic-4g-result.tar.gz preserves that run. The 16 GiB guest completed and uploaded /workspaces/kprog-raw/arange57/arange57-diagnostic16-result.tar.gz, preserving the indexed refused verdict. The full state log is retained on the PVC in that archive and in captured/full-state.log.gz.

The original arange51 worktree was saved and dropped at 15:51 UTC. Its four unlanded commits are listed in candidate-commits.txt. Restore from /workspaces/kprog-raw/worktrees-saved/kprog-arange51-20261205T155101Z or /workspaces/kprog-raw/arange57/candidate.patch in a new arange57 worktree. See result.md for the next measured step.

The captured 1,073,741,823-byte state buffer contains 782,669 instruction records across 4,763 instruction positions. B12492 (address addition), B12493 (byte mask) and B12494 (byte store) each appear 4,857 times. In the sampled B12494 states, R1 has sixteen distinct destination-map interval descriptions; R2 has zero and an unsigned-byte interval. These are measured hotspots; the full run is not represented by a complete history in the retained rotating buffer. See diagnostic-summary.json, histogram.json and hotspot-source.json. The verification driver was packaged from source commit e9533aa91ebbb0607c36f02ad53cef50a283f714; both Spark identity receipts record its hash.
