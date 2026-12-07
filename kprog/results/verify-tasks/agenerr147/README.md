Tracee post-xKDiTz: first refusal and saved-return tag representation

Collected the previously dispatched first load of 670b84d8647d3a37e79a80c611746eca4cb96818 and indexed its refusal without another claim or load. bsame.py had reported different. The checker processed 6742500 instructions and refused at B2416, invalid func unknown#-1; reported stack 344+0, static maximum frame offset 376 B. Source and verification tools: 670b84d864.

B2416 maps to native P0x5048 (ret), generated C line 66263, ARM64_SIM_A64_RET_TO. P0x5040 restores x30 from logical stack slot 26. At the unchanged return check, the checker has value 0 and tag 0 rather than RETURN (10). Instruction evidence records this static invariant; it does not establish a native semantic error.

Candidate commits (unlanded):
- 8b35155908cdafcdd843548754b03433a2f79524: isolate slot-26 tag in an additional exact word; retain 670b84d864 SP snapshot and textual initial LLVM frontend. Its generation stopped in frontend IR emission after 69.363 s at the 6291456 KiB virtual-memory limit, peak process-tree RSS 5948988 KiB. No B, comparison, claim, or load resulted.
- e9faa9d649: reuse the existing dedicated tag word for slot 26 instead. Slot 24 takes its original nibble in the shared word. This keeps the tag storage size and every native coordinate, tag value, and return condition. Design sentence: kprog/docs/design.md, “用 eBPF C 写一个目标 ISA 的忠实解释器。”

Checks passed: 133120 dynamic tag updates over every valid slot at capacities 8..512 B, checking all sibling tags after each write; 100000 exact stack-coordinate cases. The generation of e9faa9d649 runs under the same 6291456 KiB virtual-memory limit, one process, CPUs 8..19. There is no bytecode comparison, claim, or load for this candidate yet.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Full application totals belong to the coordinator census. Earlier verdicts remain attached to their original bytecode and commits. No production change landed in this session.

NEXT: Once /workspaces/kprog-raw/agenerr147/generate2.done exists, run bash /workspaces/kprog-raw/agenerr147/resume.sh once. It summarizes generation2, checks rounded combined frames <=512 B, compares candidate2 with the latest retained B using bsame.py, consults vindex, and dispatches only a newly reserved first load through spark1 in a 16 GiB guest. On result upload run python3 /workspaces/kprog-raw/agenerr147/driver.py --collect and summarize with coordinator/tools/vlog.py. On acceptance land with wt.sh land agenerr147; otherwise record its measured instruction and save/drop the worktree. If generation2 fails, record its diagnostic and save/drop the worktree before starting another representation change.

Generation launcher PID 1181459; outputs /workspaces/kprog-raw/agenerr147/generate2.log and generate2.done; expected finish approximately 05:34Z on 2026-12-07. Source and verification commit e9faa9d649. Worktree /var/tmp/kprog-worktrees/kprog-agenerr147 created about 05:20Z: land or save/drop before 08:20Z. The completed first-generation launcher was PID 1177058.

No transfer service remains running: predecessor PID 1130447 and preparation PID 1179918 were stopped. No relay request for this task is queued. resume.sh starts its transfer service and refreshes the Workspace address via hostname -I (10.42.1.20 on this session). Stop that service after result collection. Predecessor worktree agenerr145 was saved and dropped; its committed candidate remains available.

Raw evidence and scripts: /workspaces/kprog-raw/agenerr147/. Session ends under the no-wait rule with generation2 running. The measured return-tag refusal and the generation limit are recorded; the current candidate still needs its generation outcome and first verdict.
