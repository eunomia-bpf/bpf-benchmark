# Scale-one index address provenance

Run xhelparg6, 2026-12-03. Production commit 90e302c1e4acbb7cd10ef7355483d51048a4198e is landed and pushed. Candidate generation used 9dcc3d12e69004c5ef63bff07aad34c58b03427a; its three production files are identical to the landed files. The production diff is +23/-4 across verifier_shaping.py, generate_micro_sim_proofs.py and x86_sim_local_bpf.h. Pass 2 carries a scale-one memory index's pointer tag when the native base is scalar, so map stores preserve caller stack facts and actual stack stores retain range invalidation. The existing helper destination-write effect is applied to bpf_probe_read_user_str. The native default selector is unchanged. The change follows design.md's once-verified faithful ISA interpreter sentence.

| Application and scope | Before accepted | After accepted | Generated | New loads | Same B retained | Gains | Losses |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tracee, named cohort | 7/13 | 9/13 | 13 | 6 | 7 | 2 | 0 |
| Tracee, remaining six | 0/6 | 2/6 | 6 | 6 | 0 | 2 | 0 |

| Request | Before | After | New loads | After B index |
|---|---|---|---:|---:|
| post-7t9BDI | refused | accepted | 1 | - |
| post-BmIydG | accepted | accepted | 0 | - |
| post-GGEWu5 | refused | refused | 1 | 46446 |
| post-GJJQGA | refused | accepted | 1 | - |
| post-IJen2h | accepted | accepted | 0 | - |
| post-LfbSoQ | refused | refused | 1 | 197477 |
| post-O6Ccyo | refused | refused | 1 | 94755 |
| post-UL37I6 | accepted | accepted | 0 | - |
| post-d0uhYQ | accepted | accepted | 0 | - |
| post-gkyVsF | accepted | accepted | 0 | - |
| post-lMhRCh | accepted | accepted | 0 | - |
| post-q5UtGl | refused | refused | 1 | 31770 |
| post-tWMlC2 | accepted | accepted | 0 | - |

post-7t9BDI and post-GJJQGA are newly accepted, processing 3913553 and 3999927 instructions with stack depths 400 and 392 bytes. bsame.py retained seven accepted verdicts and selected six changed B for one load each. P-comparisons.json reports identical executable P and relocations for all thirteen proof objects. Loads used kprog/verify commit c6db3ef927932077af2c9cbe7b9507c483d222f9, two load workers in one 3 GiB two-vCPU guest, lab CPUs 8-19, and the baseline real inner-map shapes. Worktree/shared verification-tool digests match and the shared tools remained unchanged across loading.

The retained whole-application census at 34201beeb3 (verify-census-x86/20261203T1140Z) reports Tracee 39 accepted, 126 refused, 2 load errors and 2 without P among 169 requests. This task supplies two named gains; current application and all-program totals belong to the coordinator census.

after-summaries.tsv is the first complete vlog.py view. The post-O6Ccyo refusal text shares a line with B94755; vlog.py reports B- and the initial context line. programs.tsv records the actual processing-limit refusal and B94755 from refusal-windows.txt. P-origins.txt maps generated C line locations back to native instruction comments using the retained proof objects and the candidate renderer.

Remaining refusals:
- post-GGEWu5: B46446, 16777217 processed instructions, limit 16777216, at P+0x1089 mov BYTE PTR [rdi+r10*1],0x0 after a byte-copy loop.
- post-O6Ccyo: B94755 loop back edge, 16777217 processed instructions, at P+0xf64 call memset, with a byte-zeroing loop and size up to 4095 in the recorded state.
- post-q5UtGl: B31770 compiler tag bookkeeping, 16777217 processed instructions. Nearest prior source annotation is B31764 / P+0xcff je 0xe20 in the bounded native component loop. The exact last instruction has C line 0; its nearest annotation is recorded separately.
- post-LfbSoQ: B197477 / P+0x32f2 calls bpf_perf_event_output. R4 is event_data_map (32536 bytes); R5 has maximum 65535. Native P+0x32c3 loads a u16, +0x32cb compares against 32000, +0x32d2 caps it at 32000, +0x32d7 adds 137, and +0x32dc zero-extends AX. P's resulting size is at most 32137. B's comparison uses a masked temporary and loses the relationship to R5. This is a remaining B-side range representation problem.

The three processing-limit refusals and the range refusal remain recorded. This receipt establishes no P-side defect for them. The completed step is one generated and loaded candidate, with two gains and zero losses. No timing run occurred. Full logs, objects and scripts remain under /workspaces/kprog-raw/xhelparg6/. The task worktree was removed by wt.sh land.
