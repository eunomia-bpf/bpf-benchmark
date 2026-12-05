# Arm64 copy-loop branch-growth diagnostic

The measured-cause endpoint is complete. One diagnostic capture of retained B for post-3JT6pR at candidate 8acba9bb2b identifies repeated conditional splits in the earlier inline-copy region of generic_kprobe_process_event. The capture returned a refusal at B178031 after 7,915,053 processed instructions, with 65,537 pending jump states. The existing indexed verdict stays with its B; no ordinary load, regeneration, comparison, or index update was performed.

The capture ran once on Spark1 in a fresh arange72 destination, using agenerr21's rotating state-log path and a 16 GiB KVM guest. Its input archive, B, checker binary, guest script, and kernel identities are in capture-identity.json. The guest-script SHA-256 is 5f2243a444c04d8624817d02b8d9ebf654d03d5c41fafe189857874c2f9601e7. The checker log was summarized with the compact log reader. The full log contains the refusal and processed count; the ordinary copied log contains an earlier part of the diagnostic.

The retained 1,073,741,823-byte rotating window contains 576,772 instruction visits and 136,054 conditional-instruction visits. Counts below apply to that captured window, rather than the complete 7,915,053-instruction traversal.

| B instruction | P instruction or region | Captured visits | Evidence |
| --- | --- | ---: | --- |
| B178031 | P0xbb4, bit-2 tail test | 5,818 | Every prestate has R1 in {0,4}; the last split attempt reaches the pending-state limit |
| B178034 | P0xbb8, bit-1 tail test | 5,817 | Every prestate has R1 in {0,2} |
| B178036 | P0xbbc, bit-0 tail test | 6,011 | Every prestate has R4 in {0,1} |
| B181421 | Numeric iterator for P0xb9c..0xbb0 | 11,636 | Iterator header; P0xb9c loads, P0xba0 stores, P0xbb0 returns to P0xb9c |
| B181423 | Same bulk-copy iterator | 5,818 | Iterator-bound comparison |
| B178037, B178992, B178997 | P0xbc4 saved-pointer store lowering | 6,398 each | Memory-tag dispatch comparisons |
| B181427, B181429, B181439, B181443, B181444, B181448 | P0xb9c load lowering | 5,818 each | Address and memory-tag dispatch comparisons |

The three tail comparisons account for 17,646 two-outcome conditional split attempts in this window. These are split-attempt counts, not a decomposition of the final outstanding stack. The unchanged checker implements such an unresolved conditional with push_stack in vendor/linux-framework/kernel/bpf/verifier.c:17603; its stack_size limit check is at line 2144. The P outer backedge at 0xbe0 returns to 0x95c. B181421's captured state includes the numeric iterator at depth 322. branch-evidence.json, branch-state-samples.json, source-context.json, tail-split-counts.json and native-loop-disassembly.txt preserve the instruction mapping and state evidence.

This identifies an earlier copy bulk loop and its 4/2/1-byte tail, before the 0xcbc..0xcec region changed by 8acba9bb2b. The previous copy-tail candidate's unchanged refusal is consistent with this mapping. The next lowering change should address the measured 0xb9c..0xc0c region and the state carried around the 0x95c outer loop, preserving source loads, stores, registers, flags, tags, and fault outcomes.

| Application cohort | Before accepted / total | After accepted / total |
| --- | --- | --- |
| Tetragon | 0 / 15 | 0 / 15 |
| Tracee | 0 / 6 | 0 / 6 |

The saved source stack be50e07c6e, 0aefebbc3d, 53223f8bc4, 8acba9bb2b was restored in a coordinator-managed task worktree. No additional production edit was made. The worktree was saved and dropped at 21:09:11Z, within its three-hour lifetime; its saved diff is /workspaces/kprog-raw/worktrees-saved/kprog-arange72-20261205T210911Z/. No production change landed, and the nineteen remaining cohort requests were not generated.

The complete diagnostic archive is retained at /workspaces/kprog-raw/arange72/arange72-diagnostic-result.tar.gz and committed as three parts, each below 50 MB. Concatenating capture.tar.gz.part00, part01 and part02 in that order reconstructs the archive; capture-parts.json records each part's checksum and the complete archive checksum. Raw inputs, logs and evidence remain under /workspaces/kprog-raw/arange72/. The transfer server was stopped after upload; the diagnostic and analysis completed.
