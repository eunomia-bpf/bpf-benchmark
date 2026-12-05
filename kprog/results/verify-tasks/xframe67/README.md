# x86 frame representation investigation

Candidate production commit: 43dda46c60 (3 files, 22 additions, 12 deletions), based on 763a535aa3. The candidate is committed in the detached xframe67 task worktree and is not landed.

post-0s9h2j slot311 starts as a 4-byte, aligned-8 scalar spill. At bb.188151 it materializes the i1 comparison `%317134 = icmp sgt i64 %146092, 72` in IR block 317103. The interval endpoint is `%146092 = add i64 %146089, 176`, with %146089 a ptrtoint of the frozen pointer %.fr62102. The threshold is cell 9 times 8 in X86_SIM_L_SV_ERASE_ONE; this is the __s64 __x86_sv_end interval field. The MIR packer pairs the 32-bit spill with another scalar, producing the observed high-half-preserving update. The frame is therefore not evidence of a 64-bit source tag at slot311. Its stack slot is also reused at later blocks, recorded in trace.json.

The retained before-MIR has 30 default 8-byte cells, 56 8-byte spill cells, and 46 4-byte aligned-8 spill cells. The candidate narrows the materialized private tag words from u64 to u32, with eight nibbles per word instead of sixteen. Existing normal and copy-tag choices retain u64. The materialized mode retains its volatile qualifier, and pointer cells keep their original pointer types and volatile accesses. No private-map scalar spill representation changes. Both tag layouts occupy 16 bytes for the 31-cell representative. A host C test checks all 256 byte inputs at every cell and verifies neighboring nibbles at word boundaries: 246,016 assertions per mode, both exit 0. The candidate preserves the existing low-nibble encoding exactly. This is a representation check; its generated frame result is pending.

| Application | Named cohort accepted before -> after | Cohort size |
| --- | --- | --- |
| Tetragon | 0 -> 0 | 33 |
| Tracee | 0 -> 0 | 19 |

Retained census25 application counts: Tetragon 68/116 -> 68/116; Tracee 132/165 -> 132/165. No census refresh, new claim, checker load, verdict or landing this session. Prior post-0s9h2j, post-ule59I and post-vH7E0H rounded chains remain 896 bytes at their retained B and source commits.

## Running generation and exact next step

Generation PID 212998 (wrapper), child 213000, started 2026-12-05T20:51:52Z. It runs this worktree's kprog/verify/gen.py on post-0s9h2j, one worker on CPUs 8-19 with a 6 GiB generation-process virtual-memory limit. Outputs and logs: /workspaces/kprog-raw/xframe67/; exit marker generation.exit; objects gen/<run>-post-0s9h2j/; compressed MIR/source snapshots mir/<run>-post-0s9h2j/. Scratch: /var/tmp/kprog-tmp/xframe67/generate. The predecessor took 1566.6 seconds for this representative; the expected finish estimate is about 21:18Z. This estimate is not a measured candidate duration.

The worktree /var/tmp/kprog-worktrees/kprog-xframe67 remains available to the running generation. Its 3-hour TTL ends around 23:48Z; continue promptly and land or save/drop before then. No session remains waiting for generation.

Next: read generation.exit and gen.json, inspect the captured frame-choice.json and use xframe65/frames.py to measure the final B's rounded call chain. Compare final B against the retained xframe65/gen/<run>-post-0s9h2j/trusted_x86.bpf.o with bsame.py. A same result stops before claim/load. If the changed chain exceeds 512 bytes, record the measured representation result and save/drop the candidate. If the changed chain is at most 512, use vindex claim and load this changed B once; exit 0 retained and exit 3 busy stop before loading. Only a gaining representative advances to regeneration/comparison/eligible first loads for post-ule59I and post-vH7E0H, then wt.sh land xframe67. Every guest load runs outside the 6 GiB generation limit. Remove rebuildable scratch when this step ends; retain raw logs and measurements.
