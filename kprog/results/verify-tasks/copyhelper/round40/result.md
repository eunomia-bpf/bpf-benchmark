# ARM64 read temporary lifetimes

No production change landed. Three clean committed candidates generated only post-BGQq50. Each B differed from the most recent retained B, missed lookup, received one index claim, was loaded exactly once on Spark1 with the stock checker, and had its refusal added durably. Final lookups retain all three verdicts. Verification-tool commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Guest and collection status are 0 for all three candidates.

| Generating commit | Change | Native instruction | Recorded refusal | Processed | Reported stack |
| --- | --- | --- | --- | ---: | ---: |
| 40ecdf83eb | Direct store displacement plus read-tag identity | 0xd14, ldr x10, [x8] | B4620, stack write -520 size 4 | 3294 | 512 B |
| 94b1b2cd11 | Reuse the read tag through dispatch; compatible identity macro | 0xd7c, add x13, x25, #0x20 | B4941, stack write -520 size 8 | 3368 | 512 B |
| 3713e31c92 | Use the read result as the helper output slot | 0xda8, ldr x12, [x8] | B5153, stack write -544 size 8 | 3104 | 512 B |

The final candidate reaches native 0xda8 after the predecessor's refusal at native 0xd14. Each candidate contains stack addressing down to -584. The recorded reasons are generated-frame constraints. No source-semantic refusal was established. All earlier verdicts remain with their B and generating commits.

The actual before/after memory-read macros matched values and routes in 28,800 cases. The compatible identity path also matched 28,800 cases with its no-op formal-compiler branch selected; this was a host C check, not a CompCert proof. The actual read-dispatch macros matched values, routes and refusals in 5,200 cases. The actual helper and output-slot macros matched loaded values, source addresses, widths and fault-zero recovery in 6,500 cases. The inherited store displacement is the final round39 patch, whose 5,200 byte/tag comparisons and 33 BPF compilation cases remain recorded there. Each full candidate compiled for BPF. git diff --check passed. The cumulative production delta is 23 insertions and 8 deletions in one header plus one freeze-opening row. Design sentence: a once-verified, faithful ISA interpreter specialized to target native code.

| Application | Accepted / requests before | Accepted / requests after |
| --- | ---: | ---: |
| arm64 Tracee | 14/31 | 14/31 |
| arm64 Tetragon | 0/2 | 0/2 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| Total | 21/43 | 21/43 |

These are the round39 cohort counts carried forward with no new acceptance. No accepted request was generated or loaded. The named step completed implementation, generation, comparison and one indexed load per changed B, with the remaining generated-frame refusals recorded. No generation, transfer, collection or guest remains running. The worktree was saved and dropped because the request gained no acceptance.

Exact next step: create a task worktree at master, recover final candidate 3713e31c92 or final-production.patch from /workspaces/kprog-raw/copyhelper40/, and reduce overlapping scalar/metadata temporaries around native 0xda8. Start with kprog/arm64/arm64_sim_local_bpf.h, ARM64_SIM_L_MEM_READ_INTO / ARM64_SIM_L_MEM_READ_DISPATCH_INTO / ARM64_SIM_L_KERNEL_LOAD_INTO, and round40/candidate40c-source-window.txt plus instruction-evidence.json. The final refusal is the 8-byte spill at B5153, r10-544, generated C line 10588. Preserve bytes, addresses, tags and fault behavior. Generate only post-BGQq50, compare against candidate40c's retained B, and claim before a changed B's first load. Recover the other candidates for comparison from /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper40-20261205T065110Z. Raw generation, loads, comparisons and reproducible semantic checks remain under /workspaces/kprog-raw/copyhelper40/.
