# Doubleword store address lifetimes

No production change landed. Four committed candidates generated only post-BGQq50, each from clean source. Each B differed from the most recent retained B; each index lookup missed, each claim permitted exactly one Spark1 stock-checker load, and each result was added durably. Final lookups retain the verdicts. Verification-tool commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Guest and collection status are 0 for all four candidates.

| Generating commit | Change | Recorded refusal | Processed | Reported stack |
| --- | --- | --- | ---: | ---: |
| e8a84c9733b9a82bd06a183eff2d37435de70583 | Identity barrier on store base pointer | B4721, stack write -520 size 8 | 3178 | 504 B |
| 5d27ec0b32 | Identity barrier on store offset | B225, stack write -528 size 8 | 212 | 496 B |
| 9e3060c8a0 | Constant store displacements for all widths | B4958, stack write -536 size 4 | 3242 | 512 B |
| c04192512d | Nonnegative constant doubleword displacements | B4778, stack write -520 size 4 | 3253 | 504 B |

The final candidate emits a native doubleword write with its known displacement directly in the store instruction, retains the original path for other widths or offsets, and keeps scalar-stack alias updates. This removes the initial B225 refusal at native 0xb8. Its later refusal is a generated-frame constraint at native 0xd14, ldr x10, [x8], generated source line 10175. B4778 spills r8 as a 32-bit value at r10-520. No source-semantic refusal was established. Earlier verdicts remain with their B and generating commits.

The actual before/after write macro matched bytes and tags in 5,200 cases for each of the initial, offset and final candidates, covering ordinary memory, SKB and stack paths, widths, signed offsets and stored values. The final BPF macro compiled 32 constant offset/width cases plus one dynamic-offset case; each function contains one store of the matching width. Negative and non-doubleword offsets follow the original path. git diff --check passed. The final cumulative production delta is 16 insertions and 2 deletions in one header, plus one freeze-opening row. Design sentence: a once-verified, faithful ISA interpreter specialized to the target native code.

| Application | Accepted / requests before | Accepted / requests after |
| --- | ---: | ---: |
| arm64 Tracee | 14/31 | 14/31 |
| arm64 Tetragon | 0/2 | 0/2 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| Total | 21/43 | 21/43 |

The named step completed implementation, generation, B comparison and one indexed load per changed B, with its remaining generated-frame refusals recorded. Accepted requests were neither generated nor loaded. The worktree was saved and dropped because the named request gained no acceptance; no background generation, transfer, collection or guest remains.

Exact next step: start a fresh worktree at master, recover the final candidate from the saved copyhelper39 commits or final-production.patch, and reduce scalar temporary lifetimes at native 0xd14 in ARM64_SIM_L_MEM_READ_INTO / ARM64_SIM_L_PAIR_MEM_STEP without changing bytes, addresses, tags or fault behavior. Start with kprog/arm64/arm64_sim_local_bpf.h and /workspaces/kprog-raw/copyhelper39/post-BGQq50-final-{instruction,source,checker}-window.txt. Generate only post-BGQq50; compare against candidate39d's retained B and claim before a changed B's first load. The current blocker is the 32-bit spill at offset -520. Raw artifacts and scripts remain under /workspaces/kprog-raw/copyhelper39/.

Worktree save receipt: saved /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper39-20261205T062801Z; removed /var/tmp/kprog-worktrees/kprog-copyhelper39
