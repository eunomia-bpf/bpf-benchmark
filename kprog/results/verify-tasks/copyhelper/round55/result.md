# Five-request copy/fill continuation

All five requests have recorded verdicts at generation source f954386872ad38be2819739e96e97c93a52b314c. Verification-tool commit: c65d03ba6587a59916d4e33853e8757c12664b10. Production changes: zero. The named step ends with recorded refusal causes and instruction evidence; this round lands no source change.

| Architecture | Request | Comparison and verdict | First refusal | Processed |
| --- | --- | --- | --- | ---: |
| arm64 | post-t69qvy | changed B, first load refused | B13086, processing limit | 16777217 |
| arm64 | post-rLjXt6 | changed B, first load refused | B5169, stack write fp-520 size 4 | 2907 |
| x86 | post-3EJcuD | same B, retained refusal | B91699, stack write fp-520 size 8 | 431147 |
| x86 | post-fg2gAp | same B, retained refusal | B129246, stack write fp-528 size 8 | 212476 |
| x86 | post-vGBOlO | different from its historical B; actual-context identity matches retained post-fg2gAp B, retained refusal | B129246, stack write fp-528 size 8 | 212476 |

The largest class covers four requests: target stack writes beyond 512 bytes, with post-fg2gAp and post-vGBOlO sharing the same B/context key. The other class is the arm64 post-t69qvy processing limit. Its recorded stack depth is 448+40; post-rLjXt6 records 480+0; the x86 class records 512. instruction-evidence.json preserves each checker's refusing instruction and nearby lines. These observations record the target checker behavior; a source-level attribution or proposed semantics-preserving transformation is the next step (copyhelper56, copyhelper57).

Counts before -> after: copy/fill 33/43 -> 33/43; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2. These carry round54's baseline and this round's zero gains, rather than a global census. Earlier acceptances remain with their original B and have zero regeneration and zero reload.

Execution record: two new arm64 B were loaded once each and added to the shared index. The first arm64 guest selected an absent generation directory and wrote zero per-request load records; the corrected path produced the two first-load verdicts. The initial x86 launch exited 1 with an absent request file. A later x86 shell continued after a retained-match return and loaded post-vGBOlO once despite the retained cross-request refusal. That duplicate load is an execution mistake, remains in load-records.tar.gz and raw output, and contributes zero new verdicts or gains. The earlier verdict is preserved. reservation-reconciliation.json records removal of this task's unused reservation under its old loader identity with the exclusive index lock; other reservations were preserved.

Raw output: /workspaces/kprog-raw/copyhelper55/. verdicts.json.gz retains full request, B, prior association, comparison, contexts and verdict paths. load-identity.json records package member hashes and verification-tool commit; load-records.tar.gz retains the actual per-program logs, contexts, guest identity and execution scripts. The earlier B and logs remain at the paths in each record.

The generation-only worktree was dropped with task name copyhelper54 after all loads finished; saved state: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper54-20261205T114019Z. No background generation, guest load or transfer job remains. No external blocker.

Exact next step: create a new task worktree for the four stack-frame requests, starting from kprog/arm64/trusted_specializer.py and kprog/x86/trusted_specializer.py. Use this receipt's instruction-evidence.json and verdicts.json.gz to trace B5169 (post-rLjXt6), B91699 (post-3EJcuD) and B129246 (the two Tetragon requests) to native-frame/tag allocation and target temporary storage before selecting a semantics-preserving lowering change. Retain P and checker semantics. Generate only these still-refused requests after a source change, compare against the objects named here, and claim only genuinely new B/context identities before their first load. Address post-t69qvy's processing-limit class separately after the stack-frame step.
