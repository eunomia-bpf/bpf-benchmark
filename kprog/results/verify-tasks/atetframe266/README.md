# Return dependency candidate verdict

Named request: `post-JJoagQ`, Tetragon (`arm64_qemu_corpus_19700101_000003_665543`).

The predecessor pipeline finished and indexed the first changed-B refusal for candidate `03a45308ce9f638fd74abfca0499d30be3d45641`. Its production change follows kprog/docs/design.md specialization step 2: specialize the faithful interpreter to P and submit B to the standard checker. The candidate retains the saved return dependency locally; native X30 targets remain {0x948, 0xaac, 0xb2c}, saved at P0x28e8, restored at P0x2978 and dispatched at P0x2980. The existing default arm is retained.

| Source commit for B | Verdict | Processed instructions | Stack bytes | First refusal |
| --- | --- | ---: | ---: | --- |
| 50d248947fc8a9738370408cb9b022fee2fff61b | refused | 10,010,225 | 408 | B47011 / P0x2980 |
| 03a45308ce9f638fd74abfca0499d30be3d45641 | refused | 16,777,217 | 384 | B18562 / P0x1900 |

The changed B reaches the processing limit of 16,777,216. Its first refusal is in the helper-call expansion for native `bpf_map_lookup_elem` at P0x1900. B18560 reads an independent unspecified 64-bit environment scalar; B18561 stores its low byte at arena offset 35 (map base offset 136); B18562 reads the next independent environment scalar. Their native value domains remain 0 through 2^64-1 for each read and 0 through 255 for each byte store. The helper's native inputs are X0 = string_maps_8 and X1 = SP + 12. Native proof relocations identify the helper at P0x1900. Candidate BTF line 18429 matches the retained generated source text for that native instruction; instruction-evidence.json records this mapping basis explicitly.

The rotating full-state log retains 982,483 instruction records over 2,071 distinct B indices. Its leading native regions include P0x1900 (193,195 records), P0x190c (193,116) and P0x1918 (192,903). These are counts in the retained capture. The checker summary independently records 16,777,217 processed instructions, max_states_per_insn 19, total_states 545345 and peak_states 646002.

Verification used `c65d03ba6587a59916d4e33853e8757c12664b10`, the retained standard checker and a 16 GiB Spark guest. The generation-only 6 GiB limit was applied by the predecessor. bsame reported a different B; the predecessor reserved and loaded it once, and indexed the refusal. This task reused those results: zero generations, claims or loads. vlog.py was run on the ordinary log and on the exact last twelve lines of the full-state log; the ordinary log ends during state propagation, while the full-state tail contains the refusal and summary.

The candidate remains saved, unlanded, at `/workspaces/kprog-raw/worktrees-saved/kprog-atetframe264-20261207T044052Z/`. Its worktree was removed by the predecessor pipeline. Production changes in this task: none. Raw logs remain under `/workspaces/kprog-raw/atetframe264/results/atetframe264-001/`; this task's analysis and excerpts live under `/workspaces/kprog-raw/atetframe266/`.

| Named application | Before | After |
| --- | --- | --- |
| Tetragon | 0/1 | 0/1 |
| BCC | 0/0 | 0/0 |
| Cilium | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Next step: restore the saved candidate in one task worktree, derive the native SP interval at P0x1900 and P0x190c, and specialize the existing helper stack-release expansion for that interval. Preserve each independent environment read in ascending byte order, the full scalar and byte domains, native return targets and default behavior, with frame at most 512 bytes. Generate only post-JJoagQ, compare with the retained candidate B, and reserve/load a changed B once. No jobs remain running from this task. No external blocker.
