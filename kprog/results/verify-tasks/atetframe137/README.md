Arm64 Tetragon post-JJoagQ frame interval candidate

B at 35469e8a631998460c3b4d66c89be0d01fd40edd differs from the retained B according to bsame.py. Its single indexed stock-checker load was refused at B10094 after 5,244,508 processed instructions, with a 496-byte frame. The diagnostic is `R3 pointer += pointer prohibited`. The source worktree was saved and dropped. This task records the existing result without repeating a claim or load.

Named landed-source acceptance counts: Tetragon post-JJoagQ 0/1 before and 0/1 after; BCC, Cilium, Katran, OTel and Tracee each 0/0 before and after. Application totals belong to the coordinator census. The remaining fourteen requests follow acceptance and landing of this named request.

Next step: restore the saved chain and trace B10094 through generated debug locations to the native instruction.
