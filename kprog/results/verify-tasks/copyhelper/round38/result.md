# Unsigned page-count subtraction and carry branches

Production landed as 9131b9adbce05ec9b8960ed2d669af5231788628, Preserve unsigned subtraction bounds through carry branches. Candidate 76c1b2e5df313561960f98385eb856994f0536f0 restores the round37 memory-read and provenance changes and represents adjacent 32-bit SUBS/carry branches with the existing captured-operand CMP/writeback macro. The unsigned comparison remains on the original operands, and destination writeback retains 32-bit wraparound and all NZCV flags on both paths, including destination/source aliases. Design sentence: a once-verified, faithful ISA interpreter is specialized to the target native code. Cumulative production delta: 99 insertions and 56 deletions across two files; two dated freeze-opening rows. The incremental round38 generator change adds 24 lines. The formal copy header already had the round37 change at this worktree's base and required no edit.

The real CMP/flag macros passed 1,589,824 comparisons of result, all NZCV flags, carry-branch choice and destination aliasing, covering page counts 0..4095, 32-bit boundary values, nonzero high words and 1,000,000 generated pairs. The harness and log are retained under /workspaces/kprog-raw/copyhelper38/subs38-check.c and subs38-check.log. Python compilation and git diff --check passed. Rendering confirms 19 SUBS/carry pairs in each target, including native post-H1lcV9 0x2538/0x253c. The inherited read-routing comparison is recorded in round37.

Only post-BGQq50 and post-H1lcV9 were generated. Both had no retained acceptance, both executable identities differed from their most recent retained B under bsame.py, both index lookups missed and both claims reserved their first load. Each B received exactly one Spark1 stock-checker load, using verification-tool commit 42fcceacadeccb063f960d8a1beeaca6b036c403. Both verdicts were durably added; final index lookups return them. Guest and collection status are 0. Package identity, contexts, B objects and first-load logs remain under /workspaces/kprog-raw/copyhelper38. Generation used committed source 76c1b2e5df313561960f98385eb856994f0536f0 with empty source diffs; wt.sh rebased and landed it as 9131b9adbce05ec9b8960ed2d669af5231788628.

- post-H1lcV9: B at 76c1b2e5df313561960f98385eb856994f0536f0 accepted, processed 1,809,375 instructions, reported stack 376 B. This generating change is now on master.
- post-BGQq50: B at 76c1b2e5df313561960f98385eb856994f0536f0 refused at B225 after 212 processed instructions: invalid write to stack R10 off=-528 size=8; reported stack 504 B. The instruction spills r1 at r10-528, outside the 512 B frame. Debug line 669 maps to native 0xb8, stp xzr, xzr, [x20, #16]. This is a generated-frame constraint; no source-semantic refusal was established. Its earlier processing-limit refusal remains with its earlier B.

Retained cohort counts, before -> after:

| Application | Accepted / requests before | Accepted / requests after |
| --- | ---: | ---: |
| arm64 Tracee | 13/31 | 14/31 |
| arm64 Tetragon | 0/2 | 0/2 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| Total | 20/43 | 21/43 |

The named step is complete: implement, generate the still-refused targets, compare B, index each first load, and land the gain. Earlier accepted requests were neither generated nor loaded.

Exact next step: in a fresh task worktree at master, address the post-BGQq50 generated frame extending to offset -528. Start with kprog/arm64/arm64_sim_local_bpf.h ARM64_SIM_L_PAIR_MEM_STEP and ARM64_SIM_L_STP, kprog/verifier_shaping.py, /workspaces/kprog-raw/copyhelper38/post-BGQq50-instruction-window.txt, post-BGQq50-source-window.txt, post-BGQq50-checker-tail.txt and the retained generated B. Retain the pair-store's native bytes, address and metadata while reducing temporary pointer lifetimes. Generate only post-BGQq50, compare it with the latest retained B, and load a changed B once using the claim protocol. post-H1lcV9 keeps its landed acceptance without regeneration or reload.

No infrastructure blocker remains. Generation, transfer, guest loads and index collection finished; no background job remains. The task worktree was landed and removed. The remaining blocker is the post-BGQq50 stack-frame constraint.
