# arm64 Tracee range candidate: post-3mXO9a

The retained halfword-range candidate was applied to master 56899a5db59f3ddeac148ad62b9465c6124f46a5 in /var/tmp/kprog-worktrees/kprog-atrrange14. The candidate changes one production file by 50 insertions. Production commits landed in this step: zero. The verification utility commit is 7af777daa2130dff6b77289e410a0e3e1cdbb473. Seven renderer cases and 196608 predicate/address cases passed.

Fresh post-3mXO9a B generated in 266.5 seconds. One stock-verifier load on spark1 (spark-9773), KVM guest kernel 7.0.0-rc2+, refused at B9921: `invalid write to stack R10 off=-704 size=8`; processed 4576 instructions, reported stack depth 456. B9919 copies the task_info_map value pointer from r6, B9920 adds 8, and B9921 spills that pointer to r10-704. Object disassembly independently contains this store and maps it to generated C line 1625, LBB_END0_2013. The refusal's register and branch context is in load-diagnostic.json. This result does not establish acceptance of the original range predicate or a P-side defect.

| Application / cohort | Before | This step / after |
|---|---|---|
| Tracee historical baseline | 62 accepted / 154 with P; 92 refused; 15 no P | application census not measured |
| Tracee 21-request range group | 0 accepted / 21 | 0 accepted / 1 freshly loaded; 19 other requests pending; predecessor post-RWetOk retained refused |
| post-3mXO9a | refused at B24592; range maximum; 36633 processed | refused at B9921; stack offset -704; 4576 processed |
| Other applications | retained baseline | no requests generated or loaded in this step |

The 20-request sequential generation job remains running, PID 1319539 (launcher), child 1319542 (gen.py). Its worktree must remain available while generation runs. Poll /workspaces/kprog-raw/atrrange14/gen.log and generation.rc. Raw output is /workspaces/kprog-raw/atrrange14; intermediates are /var/tmp/kprog-tmp/atrrange14. The first completed request has already been loaded once; exclude post-3mXO9a from all subsequent load packages. next.tsv lists the other 19 requests. No guest remains for this completed load. The guest result archive was repaired after correcting the host result-directory path; B was not loaded again.

Next: preserve the existing worktree and generation job, collect completed generation records, and package/load next.tsv once per newly generated B. prepare.py describes the full package; adapt its selected request file to next.tsv and a new phase name. load.py's archive result-directory path is corrected. Transfer through Windows OpenSSH to /home/yunwei37/kprog-verify/atrrange14 on spark1. Start from load-diagnostic.json for post-3mXO9a and coordinate the auxiliary-frame class with the aframe continuation. The range candidate's semantics checks passed, but no gain has been measured. Land only after gains with nothing accepted lost among the named requests. The task worktree was created around 2026-12-03 05:37 UTC and has a three-hour TTL; save/drop it before expiry if the work cannot land. Timing remains frozen.
