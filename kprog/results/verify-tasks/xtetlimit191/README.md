# xtetlimit191: retained verdicts and publication-transfer evidence

Candidate bbef818d8d finished generation for post-13aOPX and post-1O5BCt in xtetlimit190. Both executable objects compare identical to their retained objects (digest 2b4af0243892286f801a89941dd5b7701fb8a4894be55c2c5984613d06a3067d). Both context lookups reuse the refusal recorded for B generated at 5e05f2732a in xtetlimit187. This task made zero loads and zero new generations. Both rounded frames are 480 bytes. The retained refusal is B12839 / P0xdc9, processed 2,368,975, with cursor offset -7..4102 for a 4,352-byte map value.

| Application / cohort | Before accepted | After accepted |
| --- | ---: | ---: |
| Tetragon named requests | 0/14 | 0/14 |
| Representatives | 0/2 | 0/2 |

Other applications retain their existing verdicts. The remaining twelve requests were neither generated nor loaded.

State dumps read each representative's generated native proof object using bbef818d8d source. Both ordinary and callback-summary modes have 6 stable equalities at P0x61f, 10 at P0x62b and 14 after that store at P0x62f; both have zero pending facts there. At P0x62f the initialized private pointer[-168] equals base[-200] + zext32(count[-160]), with count 4086..4096. The first representative's initial P0x75a edge has 16 stable equalities; its loop predecessor P0x78c has zero, and the P0x792 join and P0xccb have zero. Both representatives have zero stable and pending facts at P0xccb.

The production analysis has zero callers of count_publication and pointer_publication. Recognized count expressions end at P0x9cf and P0x2b3c and publish at P0x9d1 and P0x2b3f. Their pointer publications are four inline stores (P0xa40, P0xa57, P0xa72, P0xab1) and three callback stores (P0x2bb9, P0x2c02, P0x2c4d). Inline reconstruction is old pointer minus base at P0x9c4, minus consumed amount at P0x9d5, then base plus the resulting offset before each publication. Callback reconstruction subtracts the amount at P0x2b47 and adds the base at P0x2b6a. Native guards at P0x9d8/P0x9e5 and P0x2b4a/P0x2b57 establish the successful offset range 0..4095. The amount registers are subsequently written or clobbered before some publications: the current pending witness cannot simply be retained through those effects.

The positive-count edge is P0xb53 -> P0xb55. P0xb55/P0xb5a calculate 4096 minus remaining count, P0xb64 copies it to the used-count register, and the cap begins at P0xb70. The equality needed to express the P0xccb endpoint as base + 4096 - kept is absent. No endpoint substitution was made.

No production change was made or landed. The predecessor's six candidate commits remain saved; its worktree was saved and removed at 2026-12-07T15:56:43Z, within its three-hour lifetime. Saved path: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit190-20261207T155643Z. Raw results remain in /workspaces/kprog-raw/xtetlimit190 and /workspaces/kprog-raw/xtetlimit191. There are no running jobs from this task.

Next step: restore the six saved candidate commits in one task worktree, implement the two count-publication transfers and all seven corresponding pointer-publication transfers through their native arithmetic, guards, register writes, helper effects and callback joins. Resolve external callback cells using their actual roots. Once the must equality reaches P0x792 and the positive-count predecessor of P0xccb, consume it there while retaining native values and flags. Generate the still-refused representatives, compare executable identity, and load each different eligible object once under the shared claim protocol. Generate the other twelve only after a representative gains, then land on the named requests' gain.

The measured cause is the missing publication transfer. No external blocker remains. Evidence includes full source-state dumps, instruction sequences, caller inventory, native/object identity, executable comparisons, context lookups and retained refusal excerpts. No performance or paper work occurred.
