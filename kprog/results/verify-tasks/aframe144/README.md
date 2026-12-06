aframe144: arm64 Tracee native copy-tail state capture

Named request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations or loads. Full application totals remain with the coordinator census.

Retained candidate: a29ac2f8321f962d915b2729f74561853518b971 — Select the arm64 native copy-tail sequence once.
Its indexed refusal remains attached to key 44f5c7be571e4e191a411d77ae3ca71428197936ea38ee27a31f7cdbaf644b74.
Indexed stop: B25656 / P0x35f4; processed 16,777,217; frame 440 bytes.
This session performed zero B generations, ordinary verdict loads, vindex claims/adds, or production commits. bsame was not needed because no B was generated.
One logging-only diagnostic used that retained B, maps, verification binary and kernel image on spark1. Its source and verification-tool commit are a29ac2f8321f962d915b2729f74561853518b971; identity.json retains all hashes. The indexed verdict is unchanged.

The level-6 rotating capture contains 1,073,741,823 bytes, compressed to 70,183,271 bytes, with 698,751 instruction-state records across 13,603 instruction indices.
The full buffer retains processed=16,777,217, stack=440, max_states_per_insn=107, total_states=1,098,660 and peak_states=14,174.
Analysis completed at 2026-12-06T04:36:42.847007+00:00. The buffer is a rotating capture, not a complete chronological trace.
Reconstructed the candidate's generated C from its saved source without compiling or regenerating B. 3,246 BTF source statements match the reconstructed lines exactly; 3,244 of 3,366 BTF records resolve to native locations. The candidate and reference proof .text hashes match.

Measured state-growth site: the native copy-tail interval P0x3300–P0x333f accounts for 221,710 captured visits. P0x3304 (4-byte store) accounts for 78,054 visits; P0x3318 (2-byte store), 64,971; P0x332c (1-byte store), 35,547. P0x3300/0x3314/0x3328 loads account for 11,787/12,546/11,866 visits.
At B12067, mapped to P0x3304, R9 holds native tail indices 0/8/16/24/32 with 32/48/67/85/102 visits. At B11288, mapped to P0x3318, R6 holds 0/8/16/24/32 with 40/32/68/85/102 visits.
At B11927, mapped to P0x332c, R9 after adding the native stack offset 104 holds 104/112/120/128/136 with 32/45/67/85/68 visits. The instruction, source line, native comment, register histograms and proof disassembly are retained in instruction-evidence.json, analysis-summary.json and native-hot-range.txt.
The highest individual instruction counts are B12505/B12506 (755 each), in a BTF line-zero span immediately before the P0x2e0c source anchor. B12506 reloads an interval 0..31; B12507 (619 visits) checks zero. These line-zero instructions have no exact native source attribution and are recorded as unresolved.
The captured buffer has zero instruction records mapped to P0x2f34 or P0x2f38. P0x35f4 has 333 records across B25654/B25655/B25656 (133/133/67 visits). B25656 has 34 distinct R9 scalar identity states in this capture.
The native copy-tail store expansion and repeated bounded offsets are measured contributors to state growth; this capture does not establish a sole cause of the final processing limit.

Restored the saved production chain in the aframe144 task worktree. Its unit input matched native operation traces for all 256 residual inputs, and rejected two nonmatching patterns. No new production transformation was selected in this diagnostic step.
The task worktree was saved and removed; latest saved chain: /workspaces/kprog-raw/worktrees-saved/kprog-aframe144-20261206T043652Z.
Raw archive, compressed state log, complete B-source map and analysis versions: /workspaces/kprog-raw/aframe144/.
Spark retained output: /home/yunwei37/kprog-verify/aframe144-diagnostic/.
Spark diagnostic driver 1839904 and guest 1839912 finished. Workspace postprocessor 480556 finished with exit 0; transfer server 478676 stopped after upload. No background job remains.

Exact next step: restore a29ac2f832's saved chain through coordinator/wt.sh in the next task. Inspect arm64_copy_tail_entries in kprog/verifier_shaping.py and the native stack store lowering for P0x3304/P0x3318/P0x332c, using the measured indices and existing 4/2/1-byte native sequence. Reduce the repeated general-address/tag dispatch while preserving every native load/store, their ordering, register updates and accepted value intervals, within the one-helper layout. Add freeze-open evidence before the production commit. Generate only post-TNNfTY under a generation-only 6 GiB limit, compare with retained B through bsame.py, claim and load a changed B once, and land on a named-request gain.

This session completes the prompt's measured-cause endpoint. The request remains refused; a measured lowering change and acceptance gain remain outstanding. No external or running-job blocker remains.
