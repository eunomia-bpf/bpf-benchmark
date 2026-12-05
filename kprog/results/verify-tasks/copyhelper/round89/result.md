Copy/fill selected-value lifetime, round 89

Candidate 9ad1a603788cdec2839925ddf5695c28fbfa4b31 reconstructs only the reads reached exclusively by the selected R8 spill at P0x1330. The saved eleven-commit chain was restored on the current shared-tree base; candidate-commits.txt records its new hashes, ending at 383bcd6d765ba3cbc2f2224d47e16c8a07c63dc0 before this change.

The retained B at 64977c9e3f has its recorded refusal at B128618 after 212,173 processed instructions, an eight-byte R8 store at fp-528. Fresh baseline B at 383bcd6d76 compares same with that retained B (identity 8069b4b2a8f1eb8fafdd3c194c636940244abaf87320b2fc73be4aa2b49a23ea), and receives zero loads.

The prepacking MIR writes stack.344 in block 21525. Its selected value reaches exactly two reloads, blocks 22480 and 48730, mapped to P0x1378/P0x137b and P0x1dd6/P0x1dd9. Eight other accesses use this cell in separate lifetimes. Reaching definitions include the preserved private operands stack.322 and stack.325. The selection begins in block 21457 and uses raw/base/result/tag cells 322/317/325/336 before width separation. The candidate reconstructs these two reloads and retains all later writes to the reused cell. Mixed reaching definitions, address aliases and other register consumers keep their original operations.

Six directed reaching-definition cases pass. An independent execution-path enumeration agrees on 1,123 reachable control-flow graphs with cycles and joins. The 4,088 guarded length cases preserve ordered memory offsets, exit registers and comparison operands for the restored qword lowering. The candidate keeps that lowering unchanged.

A full MIR-to-frame diagnostic at 9ad1a60378 reports 528 bytes after removing the selected snapshot. Thus the initial spill is reconstructible, and other live storage still determines a frame above 512 bytes. frame-diagnostic.json records the transformation and frame. The diagnostic live-out maximum at P0x1330 falls from 63 to 62 cells; P0x43a9 remains 64 and P0x458b/P0x4752 remain 65. The measured peak is 65 live cells at blocks 194172–194176, with 66 storage colors. Those later lifetimes, rather than the removed early snapshot, retain the frame peak. remaining-frame-peak.json records the exact live sets. snapshot-source-mapping.json and spill-definition-use.json retain instruction evidence.

Both named requests are generating at 9ad1a60378. The load driver compares each result against round87, stops on same, retained and busy results, and loads only a newly reserved changed B. Guest loads run outside the generation memory limit. Raw output is /workspaces/kprog-raw/copyhelper89/. The production candidate remains committed in its task worktree while these jobs read its source.

Inherited accepted/total counts, with candidate verdicts pending:

| Application/cohort | Before | Recorded after |
| --- | --- | --- |
| Named x86 Tetragon | 0/2 | 0/2 |
| copy/fill cohort | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

Exact next step: read load-driver.exit, load-0.exit, load-1.exit, load-decisions-*.json and loads-*.results.json, then summarize the first refusal with vlog.py. Generation PID 78194, lifetime analysis PID 81927 and indexed-load driver PID 82294 were started by this task; pending-processes.json records which remain running. Expected completion is about 23:25Z on 2026-12-05. The generation log is candidate-generation.log; each named request has a gen-x86 directory. The lifetime analysis writes lifetime-graph.json. The driver writes comparison, claim, verdict and guest-log evidence for each request.

When outputs exist, extract the new qword-site live maxima and the new B's first refused instruction. Land copyhelper89 only if the named requests gain, then record its landed source identity. Otherwise retain these verdicts, save/drop copyhelper89, and continue from the measured live-storage peak. The worktree was created about 23:02Z and has its three-hour deadline about 02:02Z on 2026-12-06. The remaining compiler issue is the candidate's measured 528-byte frame. The next session starts from the committed candidate rather than regenerating or reloading any already recorded B.
