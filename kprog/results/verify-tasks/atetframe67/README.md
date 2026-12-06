# Tetragon post-JJoagQ candidate verdict

B generated at 5d8324c98e049a00ae456673f9b3b2c090f46cec has an indexed refusal. Verification used c65d03ba6587a59916d4e33853e8757c12664b10. The completed atetframe65 driver compared with the retained B using bsame.py (different), reserved the key once, loaded once on Spark and indexed the refusal. This session performed a read-only index lookup and zero generations, claims or loads.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | frame group, retained atetframe65 count | 0/16 | 0/16 |

Other applications have zero generation and zero loads. Other frame-group requests retain their records. The previous B at 8630d60224 remains refused at B692728, P0x3e0 (162,942 processed). The new B at 5d8324c98e is refused at B33804 (702,715 processed; frame 504 bytes): addition flag lowering applies bitwise complement to a map-value pointer.

BTF maps B33804 to ADDS_IMM X2,X8,8; the retained native proof object places this instruction at P0x2fdc in filter_file_type, followed by b.pl at P0x2fe0. The checker trace shows a process_call_heap map-value pointer entering B33802 (add 8), B33803 (register copy), then B33804 (complement). arm64_sim_direct.h BODY_12 invokes KPROG_ARM64_EXEC_ARITH_WRITEBACK; arm64_flags.h computes overflow using a complement/XOR expression. instruction-evidence.json retains the exact mapping, trace, native disassembly and source excerpts. This records the lowering type conflict; it does not infer that P has a semantic fault.

Candidate 5d8324c98e remains unlanded. wt.sh drop saved the worktree to /workspaces/kprog-raw/worktrees-saved/kprog-atetframe63-20261206T011849Z and removed it. HTTP PID 209292 was checked as the task server and stopped. Generation PID 208973 and driver PID 209293 had exited. There are no pending jobs for this step.

Next: restore candidate 5d8324c98e with wt.sh in a fresh task worktree; trace the live N/Z/C/V uses at P0x2fdc and implement semantics-preserving addition flag lowering that retains the pointer type. Generate post-JJoagQ, compare against this retained B, and load a changed B once through the index protocol. On an acceptance gain, land and then handle the fourteen remaining requests. Blocker to landing: the recorded B33804 type refusal.

Raw output: /workspaces/kprog-raw/atetframe63/; mapping and drop record: /workspaces/kprog-raw/atetframe67/.
