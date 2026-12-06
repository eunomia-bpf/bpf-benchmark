Proof-only migration of the tag6 register-pointer branch, its null-comparison flag and the dependent load boundary.
3af7bb00b63ffed8b08854be0a8dc2d59e30a8f0 Align byte fault proof with the tag6 register pointer branch
c4f52d458df3aabd350742645ae660919b65a275 Align byte fault flag proof with the resolved register pointer
61fafedc88748c18229816bf516b9166bc076514 Carry the resolved byte pointer boundary through the fault exit
Proof changes: 191 additions / 319 deletions.
Production changes: 0. Generated B: 0. Checker loads: 0. Timing runs: 0. New admissions: 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4737 -> 568/4722; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Build statuses (0 pass, 1 fail, null no completed status): {"fault": 1, "fault2": 1, "fault3": 1, "fault4": 0, "input": 1, "input2": 0, "exit": 1, "exit2": 1, "exit3": 1, "exit4": 1, "exit5": 1, "exit6": 1, "exit7": 1, "exit8": 0, "closure162": 1, "full162": null, "check162": null}.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteDataRoute.lean:54:118: Application type mismatch: The argument
No background jobs remain. Ordered confirmation PID 233035 exited with status 1 after closure; full build and make check were not started.
Next step: Migrate KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteDataRoute.lean:54:118: its source theorem still equates the extracted tag with Sloop (Ssequence s_trusted_arm64_arm64_sim_xdp_635 s_trusted_arm64_arm64_sim_xdp_636) Sbreak. Inspect the current tag extracted from ByteFaultExit.data, align that source equality and the dependent tag-loop proofs with the current source, and carry the (cell, word, target) state boundary through later byte-load proofs. Derive the GOT symbol weak pointer validity on stores.after when composing ByteInput.execute. Build and commit each focused proof step, then run closure, full lake build and make check in order under CPUs 16-19 with LEAN_NUM_THREADS=2.
Receipt: kprog/formal/results/m5-m6-formal162-20261206. Shared-tree proof-only task; no task worktree created.
