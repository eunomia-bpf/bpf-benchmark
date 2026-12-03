# arm64 Tracee range-group checkpoint

Two newly generated B programs were each loaded once in one Spark1 KVM guest. Generation source: 91594c824c2cf5005447f0d231e774d7395ae17d; kprog/verify revision: c6db3ef927932077af2c9cbe7b9507c483d222f9. The guest completed both requests and powered off. manifest.json records the hashes of P inputs, B objects, proof objects, the verify-b executable, and the guest verification script. The verification tool and production generator have no changes in this step.

| Request | Baseline | New B | Processed before / after |
|---|---|---|---|
| post-RWetOk | refused, B4901 | refused, B28312: invalid func unknown#-1 | 158698 / 310740 |
| post-3mXO9a | refused, B24592 | refused, B29045: R0 min value is outside of the allowed memory range | 36633 / 392161 |

| Application / scope | Before | After this step |
|---|---|---|
| Tracee named batch | 0/2 accepted | 0/2 accepted |
| Tracee full application | Baseline 62/154 | Full census unmeasured |
| Tetragon | Baseline 49/114 | No loads; full census unmeasured |
| Katran | Baseline 1/1 | No loads; full census unmeasured |
| Cilium | Baseline 10/27 | No loads; full census unmeasured |
| BCC | Baseline 22/23 | No loads; full census unmeasured |
| OTel | Baseline 4/6 | No loads; full census unmeasured |

The original Tracee range group has 21 requests, all refused in its baseline. post-OS7OZf retains the accepted atrrange19 run (production cc828d9778, receipt 8e9fd9ea83); its B was not loaded again. Two other requests have the new verdicts above; 18 requests retain their next loading opportunity. The two new refusals are a simulated-stack map access at offset 256 of a 256-byte value (post-3mXO9a, B29045) and an unknown#-1 helper call (post-RWetOk, B28312). Their auxiliary B stack depths are 496 and 488 bytes. aframe-routing.tsv has zero rows because neither current first refusal is a stack-write refusal. load-diagnostic.json records the nearby checker register/branch state and B instructions. A P-side defect has not been established for either new refusal.

The session checkpoint follows the six-request generation launch. Generation launcher 1463966 / gen.py 1463968 continues in /var/tmp/kprog-worktrees/kprog-atrrange20 at 91594c824c2cf5005447f0d231e774d7395ae17d. Preserve it until generation.rc exists and the processes exit. Four requests in generation-requests.tsv have no new load in this session. checkpoint.json and process-checkpoint.txt describe readiness at 2026-12-03T07:20:39.067969+00:00. After those generations finish, load only the still-unloaded requests once each. remaining-load.tsv lists all 18 outstanding requests, including those four; pending.tsv lists the 14 not started by this session. Use the existing worktree and its gen outputs for the four active/queued requests. Worktree creation was 2026-12-03T07:04:47Z; its three-hour deadline is 10:04:47Z. Then drop atrrange20 with wt.sh after process exit. Start any further generator change in a new task worktree on master.

atrrange14 finished with generation.rc=0 and both recorded generation processes exited. wt.sh drop saved it at /workspaces/kprog-raw/worktrees-saved/kprog-atrrange14-20261203T070447Z and removed its worktree. Its raw generation outputs remain.

Raw records: /workspaces/kprog-raw/atrrange20. Production changes: zero. New timing runs: zero. The next dependency is the completion of the remaining B generation, followed by its first stock-verifier loads and aframe follow-up on the recorded refusals.
