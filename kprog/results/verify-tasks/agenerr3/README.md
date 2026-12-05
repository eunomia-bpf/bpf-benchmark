# Tracee arm64 copy-function state

Completed 2026-12-05T06:31:21.466937+00:00.

The three named requests are post-BYpc61, post-JKA8lH and post-xKDiTz. Generation is 3/3 -> 3/3; acceptance is 0/3 -> 0/3. Preflight found no retained acceptance for them. Other applications were outside this task; complete application counts remain the coordinator census's responsibility.

Candidate 7d229ae342351470d4ff3fac2ab6ac34c1339e68 applies the saved frontend setting disabling jump-threading duplication and gives the existing scalar byte-copy helper a non-inlined global function boundary. Its body, byte order, recovered-read choices, writes and native exits are preserved. Production difference: +3/-2 lines; dated freeze-opening records: +2; tests: zero. It follows design.md's faithful interpreter specialization through compiler constant propagation. Generation repair 590469645a remains on master.

Generation used the task worktree's gen.py, three processes on CPUs 8-19 under 6 GiB each. The source-identity guard recorded two attempts because the candidate was committed during the first; both attempts remain on the PVC. Final objects identify the candidate commit. All three compare different with bsame.py against their most recent retained B, obtained first-load claims, and were loaded once through Spark arm64 KVM. Each verdict was added durably to the shared index. Verification utilities: 482f04e9da22617e79decaee7639f83cf2e43f90. The driver checked guest image and verify-b identities. The two batches contain 1 and 2 requests.

| Request | Refusing instruction | Processed | Total states | Peak states | Stack bytes |
|---|---:|---:|---:|---:|---:|
| post-BYpc61 | B5204 | 16777217 | 1225028 | 16342 | 432+0 |
| post-JKA8lH | B5204 | 16777217 | 1225028 | 16342 | 432+0 |
| post-xKDiTz | B23507 | 16777217 | 1327148 | 15174 | 448+0 |

All three reach the stock processing limit 16777216. B5204 for post-BYpc61/post-JKA8lH tests a destination pointer after a tagged byte read; generated source line 10155 maps it to native 0xd08, ldrb w10, [x10, #1]. B23507 for post-xKDiTz subtracts w0 from w3 after a slash-byte store; line 55648 maps it to native 0x49a8, sub w22, w22, w13. candidate-evidence.json keeps adjacent instructions, complete recorded state and source context for each. Each earlier verdict remains with its own B and source.

There was no named acceptance gain. No production change landed. The candidate was saved and its worktree dropped: saved /workspaces/kprog-raw/worktrees-saved/kprog-agenerr3-20261205T062915Z
removed /var/tmp/kprog-worktrees/kprog-agenerr3

Raw data: /workspaces/kprog-raw/agenerr3. evidence.tar.gz retains B/proof objects, both generation-attempt records, exact source association and patch, contexts, comparisons, claim/add receipts, loader identities, checker logs, instruction evidence and execution scripts. The transfer server and compiler scratch were cleaned after collection. No generation, driver or guest load remains running.
