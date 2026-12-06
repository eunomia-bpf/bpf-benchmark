copyhelper130 — cross-stage cursor relation and budget boundary

Completed the measured-cause step. Restored the five copyhelper129 candidates on 9c944c83a0, checked the native cursor relation across the copy stages, and recorded the precise boundary of the earlier-base proof. No new production transformation landed.

Candidate commits (saved, not landed):
- 5f9be14fcf — Retain residual-copy index proof candidates for cursor analysis (three source/open-row files, 1,803 additions and 24 deletions).
- 75d9156f54 — Retain saved residual-copy proof regression inputs (15 test files, 841 additions).
They preserve the five predecessor candidates f2ba3d6451, 71bf4f2bd6, 0d0a718f5d, dd19cff5bc and 6e6654c334. Saved at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper130-20261206T085525Z; the task worktree was removed.

Native invariant:
Define K at entry to P0x22ba as ([RSP+0x20] + RBP - R13) modulo 2^64. Backward affine substitution over the source analysis CFG proves 14 identities from that entry, with private-slot disjointness facts and conservative helper-write checks. At entry to P0x4562 (immediately after P0x455f), RDI = K + R13. At entry to P0x472c (immediately after P0x4729), RDI = K + R13. Both following MOV instructions copy that exact raw cursor to R14.

The remaining identities cover the pre-budget states P0x4287, P0x4474, P0x4648 and P0x47da, the four continuation states P0x42a6/P0x4493/P0x4663/P0x47f5, and the four budget-exhaustion jumps P0x429a/P0x4487/P0x4657/P0x47e9. Before each cursor advance the exact relation includes the preceding copied length: at P0x4648, R14 + [RSP] = K + R13. Thus replacing the old raw R14 directly by K + R13 before the next ADD would add the length twice. Reconstructing that old register requires K + R13 - preceding_length, modulo 2^64; the original ADD must retain its native flag behavior.

Earlier-base boundary:
Tracing the stores B110094/B110104/B110131 leads through P0x455f, P0x437f and P0x22c2 to the cursor-base store P0x1311. That store contains the previous [RSP+0x20] plus the then-current R13. The earlier slot definition is P0x461, containing the R14 value captured at P0x20f plus 12.

Trying to prove the cursor relation against the earlier slot value at P0x1309 stops at P0x15c3, bpf_probe_read_user. The live private slot is native offset -264 ([RSP+0x20], with RSP=-296). At that call source analysis reports destination alias False, destination tags 95 (including the private-stack tag), and no constant length. The proof cannot establish disjointness of that write from the saved-base slot. This is an unproved analysis premise, not a claim that the helper actually overwrites the slot or that P has a semantic fault. No assumption of disjointness was added.

Budget boundary:
For nonzero budget b and selected length n <= b, the updates preserve (R13 + b) modulo 2^64, including budget exhaustion. Zero is a sentinel: the selected length may be positive while b stays zero. budget_unit.py checks the decoded update instructions, 98,298 arithmetic cases (12,285 zero-sentinel cases and 61,299 exhaustion cases), and six local length-guard declines. Two scalar-region assignments with the same root K=1234, zero budget and current count=5 produce R13=110/R14=1344 and R13=118/R14=1352. These assignments satisfy the region's scalar conditions; they do not assert full-program reachability. Budget and current count alone therefore do not determine accumulated progress under the available facts.

Validation:
The cursor proof detects six ADD-to-SUB changes, a changed cursor MOV and an alternate CFG entry. The restored tests pass 20,480 residual overlap/index cases and 6,144 residual move identities, including their counterexamples. Source analysis reports a 296-byte native frame, 4,311 source states and 3,069 private-slot disjointness facts. These source-analysis dimensions are distinct from the retained B's 512-byte combined checker frame.

Verdicts and counts:
The retained B generated at 74134bdd449cba86c6efd66358e49c30e7ea74ba keeps its recorded refusal for post-fg2gAp at B125895/P0x4778, after 16,777,217 processed instructions, with a 512-byte frame. post-vGBOlO keeps its identical retained indexed refusal. Artifact hashes are in identity.json. There is no newly generated B, bsame comparison, claim, ordinary load or diagnostic load in this task. No cursor substitution was emitted because reconstructing live R13 from budget and count is not proved on the zero-sentinel path.
Inherited counts before -> after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. No census was run.

Exact next step:
Prove the P0x15c3 destination's disjointness from native slot -264 using its decoded masked destination, R15 map provenance and resource extent; extend the earlier-base identity to P0x1309 without assuming that premise. Then establish a representation of the nonzero-budget baseline and zero-sentinel accumulated progress that reconstructs both live R13 and raw R14, preserving native flag behavior and a combined frame <=512 bytes. Only after that source-equivalent replacement exists, regenerate the two still-refused requests in a task worktree, compare their retained B with bsame.py, claim each changed B, load each reserved B once, and land on a named-request gain.

Raw evidence: /workspaces/kprog-raw/copyhelper130/. No task worktree, generation intermediate or running background job remains.
