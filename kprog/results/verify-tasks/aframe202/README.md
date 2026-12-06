# aframe202: frontend macro-location memory attribution

The saved candidate is ceb8757da52fca14b715c9563858bd104eca7727, Separate macro preprocessing from arm64 frontend IR generation. It was committed in the task worktree and saved without landing. The eight restored predecessor commits and their new hashes are in candidate-chain.txt. The worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-aframe202-20261206T130900Z.

## Measurements

The aframe200 promotion diagnostic finished with exit 134, peak RSS 6,187,020 KiB and PromotePass last reported. It was read once; its earlier measurements stay with their commits.

A production-flags frontend heap diagnostic on ec670c551a restored as 700068acc8 failed with exit 134 after 64.76 seconds and peak RSS 6,119,968 KiB. The largest tracked live allocation was 805,306,368 bytes (768 MiB) in clang::SourceManager::createMacroArgExpansionLoc, allocated through SmallVectorBase::grow_pod and TokenLexer::updateLocForMacroArgTokens. The generated entry has 6,005,820 source bytes, 117,958 lines and 6,052 ARM64_SIM_RUN_KNOWN_OP3 expansions. These decoded-operation macros repeatedly expand nested register-read and register-write arguments. The snapshot reached the license declaration after the entry and included CodeGen variable-scope construction.

The profile tracks exact live requested sizes only for malloc/calloc/realloc blocks of at least 4096 bytes. Tracked groups over 1 MiB account for 824.4 MiB. Smaller blocks, aligned allocations and allocator overhead are outside the profile. Thus 768 MiB is the largest tracked allocation, not a full attribution of the approximately 6 GiB RSS. profile-setup.log/time retain a diagnostic setup failure involving the shell include path; its compiler was terminated before the production-flags diagnostic began.

Candidate ceb8757da5 preprocesses in one process and compiles the resulting token stream in another. It retains line markers, compiler flags and type declarations. Design sentence: design.md compilation pipeline step 2 specializes the faithful interpreter to P and compiles the generated C into B for the stock checker. Focused direct/preprocessed compilation agrees on 163,840 cases at O0 and at O2, including tag/index side effects. BPF instructions agree and all 598 BTF bytes agree. The fixture uses the predecessor's portable host equivalent of the existing zero-mask assembly; its BPF object uses the original assembly.

The candidate's one production generation of post-5VMIVk completed preprocessing and failed in the frontend after 94.8 seconds. Outer generation peak RSS was 6,104,364 KiB under the 6,291,456 KiB address-space limit. The frontend's 250 ms RSS sample reached 6,084,492 KiB. The failure stack now identifies CodeGenFunction::EmitAutoVarAlloca after parsing the entry, at generated source line 117958 (the license declaration). It produced no B. The frontend peak therefore remains at the memory bound; this run provides no completed-frontend peak reduction. No optimization pass ran in this candidate generation. The generator sets KPROG_REAL_CLANG internally, so the attempted phase timing wrapper did not wrap clang; phase-sampled.json and generation.time supply the candidate RSS evidence. No B comparisons, index claims, loads or new verdicts occurred.

## Counts

Retained census counts from the predecessor receipt are unchanged; no census refresh was performed.

| Application | Before | After |
|---|---:|---:|
| bcc | 23/23 | 23/23 |
| cilium | 28/28 | 28/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 139/169 | 139/169 |
| Total | 263/349 | 263/349 |

The named 20-request cohort remains without B: Tracee 13 and OTel 7. Only its first memory-bound request was generated. Retained accepted requests were not generated or loaded.

## Next step

Restore candidate-chain.txt through wt.sh in a fresh task worktree. Attribute the remaining frontend memory at EmitAutoVarAlloca with a profile that includes sampled small allocations and aligned allocations, separating AST, LLVM IR and debug metadata. The current >=4096-byte malloc profile leaves most RSS unattributed; do not choose another temporary-allocation count reduction on that evidence alone. Reduce the measured contributor while preserving entry semantics, helper layout and BTF, check focused O0/O2 agreement, and measure the changed frontend once under 6 GiB. When generation is bounded, generate the eligible named cohort, compare the two retained refused B with bsame.py, claim changed B and load each reserved B once in the 16 GiB guest outside the generation limit; land only when the named requests gain.

Raw data: /workspaces/kprog-raw/aframe202/. No background jobs remain. The blocker is the production frontend memory limit. This step ends with the measured macro-location contributor and the candidate's later IR-generation failure recorded.
