Completed post-JJoagQ candidate comparison, first Spark load, indexed verdict, instruction mapping, and worktree save/drop. No production landing.

Unlanded candidate commits:
95b0655d97 Preserve scalar tag identity during arm64 frame investigation
04a9690c12 Preserve zero-extended copy identity in arm64 frame lowering

Tetragon cohort: 0/16 -> 0/16 accepted; post-JJoagQ: 0/1 -> 0/1. Other applications were not processed.
B at 04a9690c12: refused at B554235, processed 24,327, invalid func unknown#-1, checker stack 440 B. P mapping: 0x380 ret, x30 restored at 0x378. Verdict indexed after exactly one load. Earlier B at 5b78aef7fa retains its refusal at B490057, processed 1,237.

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe45-20261205T214703Z. No jobs remain. HTTP server PID 279075 stopped; Spark worker PID 1759530 completed its upload and exited, confirmed by spark-relay/res/atetframe49-2.out.

Exact next step: restore saved candidates in a fresh task worktree; trace x30 value/tag through P 0x378 ldp and P 0x380 ret into B554235. Preserve native return semantics and existing refusals. If a lost static invariant is established, fix its lowering, generate post-JJoagQ, compare against retained B, and claim/load a different B once. Integrate external stages only after a gain.
Blockers: none. Receipt: kprog/results/verify-tasks/atetframe49/README.md.
