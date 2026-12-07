No production landing. Native map-copy extent classified; task complete.
Candidate c5151f69a7747270a332ede4c732348e29078d1b — Restore native interval lowering for Tracee boundary analysis (283 additions, 18 deletions, including four freeze rows); saved, worktree removed.
The four restored production files equal 4dc9aadfd5. Native proof objects are byte-identical.
post-8wjan3 generation: 85.6 s. bsame same; retained refused verdict reused; zero claims, zero loads.
Retained B at 4dc9aadfd5: refused B112438/P0x2204, processed 29,290, frame 384 B.
Native direct CRED_T case: table[14]=88, RBX=task_info_map+152, value size200, remaining48. P0x2190 word-copy offset48 reads bytes200..207. Native P supplies no bound to48 on this decoded case.
Length88 is even, so that case skips the final byte at P0x2204. The retained byte-site refusal does not establish a native byte read there for CRED_T; the native word-copy extent is independently outside the value.
All source predecessors and type handling are recorded in native-access-evidence.json and evidence.tar.gz. No native out-of-range read was executed.
Tracee named 0/2 -> 0/2; named request 0/1 -> 0/1; supplied x86 census299/385 unchanged, no census run.
Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-xpair16-20261207T015043Z.
Raw objects/logs: /workspaces/kprog-raw/xpair16/. No background jobs or pending claims.
Next: coordinator records this request's ordinary native map-extent refusal and assigns the next unresolved compiler problem. A future acceptance change for this request needs native evidence excluding the CRED_T case on this path; adding a copy cap would change P.
Blocker to acceptance: native direct-copy size88 exceeds map source extent48 on the decoded CRED_T path. No blocker remains for this classification step.
