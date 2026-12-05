# Tracee arm64 shared-path frontend candidate

Completed 2026-12-05T06:10:32.751883+00:00.

The three named requests are post-BYpc61, post-JKA8lH and post-xKDiTz. The earlier generation repair is already on master as 590469645a. It separately preserves the original LLVM O2 allocation-failure record and the subsequent successful generation record in ../agenerr/. This task started at fd16232afd2232b1d631b088bd93ee17ff63dc3e with all three generated and refused.

The candidate disables LLVM jump-threading block duplication in the existing arm64 O2 frontend. Production difference: 2 added lines, 1 removed line in kprog/arm64/trusted_specializer.py; zero tests. It follows design.md's faithful interpreter specialization by compiler constant propagation. P, the checker and the runtime operations are preserved. All three candidates generated. Generation source identity is the base commit plus source.patch, SHA256 108222967c9c32fa927bba4279a1da5f668c30d2714299730be6097b58762f28.

All three compared different with bsame.py against their most recent indexed retained B. Each obtained a first-load claim, was loaded once on the existing Spark arm64 KVM guest path, and had its refusal durably added to the shared verdict index. Verification utility source: fd16232afd2232b1d631b088bd93ee17ff63dc3e. Each guest's Image and verify-b identities were checked by the retained driver. The two batches contain 1 and 2 requests. No retained accepted request was generated or loaded.

| Request | Refusing B instruction | Processed | Total states | Peak states | Stack bytes |
|---|---:|---:|---:|---:|---:|
| post-BYpc61 | B86879 | 16777217 | 1294546 | 29143 | 512 |
| post-JKA8lH | B86879 | 16777217 | 1294546 | 29143 | 512 |
| post-xKDiTz | B87127 | 16777217 | 1411498 | 29337 | 504 |

These are processing-limit refusals. For post-BYpc61 and post-JKA8lH, B86878 writes a zero byte to fp-9 and B86879 tests w8 at the byte-copy iterator. For post-xKDiTz, B87126 sets w7 to zero and B87127 starts an immediate load. candidate-evidence.json preserves the adjacent instructions and interval facts. baseline-evidence.json separately preserves the latest previous refusals at B90369, B90369 and B92365; ../agenerr/ preserves the earlier B86032/B74297 observations. Every verdict stays associated with its B.

Named Tracee acceptance is 0/3 -> 0/3; generation is 3/3 -> 3/3. The original generation change was 0/3 -> 3/3, already recorded by agenerr. Other applications and the complete application census were outside this task; the earlier reference census remains in ../agenerr/counts.tsv.

No acceptance gain was obtained. The plain production commit also met the frozen-path hook: the path's latest opening was 2026-12-04 and the Workspace UTC date was 2026-12-05. The hook was retained. No production commit was created or landed. The exact candidate patch was saved in /workspaces/kprog-raw/worktrees-saved/kprog-agenerr2-20261205T060922Z/uncommitted.patch and in evidence.tar.gz.

Raw data are retained at /workspaces/kprog-raw/agenerr2. evidence.tar.gz contains candidate objects, logs, gen metadata, contexts, source association, comparisons, claims and index-add receipts, prior/candidate instruction contexts, and native-loop structure. The generation job, driver and Spark workers completed. The task worktree was dropped. Transfer service and compiler scratch are cleaned after receipt construction.
