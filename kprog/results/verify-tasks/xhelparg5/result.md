# Next step

Completed candidate: Tracee cohort 7/13 -> 7/13; remaining six 0/6 -> 0/6; zero gains and zero losses. Candidate commit 7cff6d40d6 (+1/-1 production line) is saved, not landed, under /workspaces/kprog-raw/worktrees-saved/kprog-xhelparg5-20261203T130411Z/. Its task worktree was dropped. No generation/load process remains.

Start from README.md, programs.tsv, next-diagnosis.txt, origin-and-store-windows.txt and refusal-windows.txt in kprog/results/verify-tasks/xhelparg5/. Retained candidate B/proof objects: /workspaces/kprog-raw/xhelparg5/gen/; full logs: verdicts/ here and the matching raw directory.

Exact next action: create the next task worktree from current master and preserve effective-address provenance when native SIB addressing combines a scalar base register with a map pointer in the index register. Inspect kprog/x86/x86_sim_local_bpf.h:X86_SIM_L_EXEC_STORE and X86_SIM_L_STORE_ADDR_TAGGED_OFFSET plus the pass-1 memory-typing bindings. post-7t9BDI P+0xe1c, mov DWORD PTR [rdx+r14*1+0x8a],eax, is the concrete anchor. B23810-B23830 clears saved facts even though the effective destination is a map value. Retain invalidation for actual overlapping stack writes and retain native semantics. The preceding bpf_probe_read_user_str also globally clears facts at master, so include the saved helper-effect correction when needed for this path.

Trace the corresponding first remaining fact loss for post-GGEWu5, post-GJJQGA, post-LfbSoQ, post-O6Ccyo and post-q5UtGl. No P-side cause was established. Generate changed B from the next worktree, compare against this receipt's B with bsame.py, and load only different B once. Accepted controls: post-BmIydG, post-IJen2h, post-UL37I6, post-d0uhYQ, post-gkyVsF, post-lMhRCh and post-tWMlC2; these candidate B are identical to their retained xhelparg4 B. Land on a named-program gain with zero accepted losses. Application-wide counts come from the coordinator census.

Blockers: no infrastructure blocker. The remaining compiler address-provenance loss prevented acceptance gains.
