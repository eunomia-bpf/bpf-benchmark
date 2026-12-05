# ARM64 memory temporary lifetimes

Landed production commit e7387d295d, generated as ffa2a9976e38ca85566a056168af63f2ec4d9de4. post-BGQq50 is accepted. The production header blob is identical before and after rebasing; the sole merge conflict joined independent freeze-opening rows. The delta is 23 insertions and 8 deletions in kprog/arm64/arm64_sim_local_bpf.h, plus one freeze-opening row. Design sentence: a once-verified, faithful ISA interpreter specialized to the target program.

The inherited round40 candidate uses constant doubleword store displacements, consumes the read tag locally, reuses it through read dispatch, and uses the read output as the helper destination. Current master includes 3a01e048f7 slot-tag packing. The combination reduces the deepest generated stack address to 480 bytes. Native bytes, addresses, metadata, widths and fault behavior follow the same memory routes.

| Generating commit | Request | Verdict | Instruction/reason | Processed | Deepest stack address | Reported stack |
| --- | --- | --- | --- | ---: | ---: | ---: |
| 7bf98cd97b | post-BGQq50 | refused | B5388, 8-byte stack write at -520 | 8,079 | 552 B | 512 B |
| ffa2a9976e | post-BGQq50 | accepted | ordinary checker acceptance | 4,283,439 | 480 B | 480 B |

The master-only refusal maps to generated C line 10491, native load x8 from [x13]; its source association and instruction window are retained in instruction-evidence.json and master-checker-window.txt. Earlier verdicts remain with their B and commits. Both generated B differed from the most recent retained B under bsame.py, missed lookup, received one claim, had exactly one actual Spark1 stock-checker load, and were added durably. Final lookups retain both verdicts. Verification-tool commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Two initial guest invocations ended before any load because of a binary path mismatch and then reuse of that invocation's output directory; corrected packaging and a fresh directory produced the master-only B's first load. Both actual-load guest statuses are 0.

The recovered production patch is exactly the round40 patch on the current header. Its existing checks remain recorded in round40: 28,800 memory-read value/route comparisons; 28,800 compatible identity cases; 5,200 dispatch cases; and 6,500 helper/output-slot value, address, width and fault-zero cases. Round39 retains the store's 5,200 byte/tag comparisons and 33 BPF compilation cases. These semantic checks were not repeated. Both new full B compiled, git diff --check passed, and the landed header identity was checked. Accepted requests were neither generated nor loaded.

| Application | Accepted / requests before | Accepted / requests after |
| --- | ---: | ---: |
| arm64 Tracee | 14/31 | 15/31 |
| arm64 Tetragon | 0/2 | 0/2 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| Total | 21/43 | 22/43 |

Counts carry forward round40's cohort and add this one acceptance. The named step is complete. No blocker remains for post-BGQq50. Exact next step: xhelparg and alimit continue from e7387d295d on their still-refused named requests, starting with kprog/arm64/arm64_sim_local_bpf.h and this round's instruction-evidence.json. post-BGQq50 keeps its retained acceptance without regeneration or reload. No generation, transfer, collector or guest remains running. wt.sh land removed the worktree. Rebuildable compiler intermediates under /var/tmp/kprog-tmp/copyhelper41 were removed after the step; raw B, logs, packages and scripts remain under /workspaces/kprog-raw/copyhelper40/.
