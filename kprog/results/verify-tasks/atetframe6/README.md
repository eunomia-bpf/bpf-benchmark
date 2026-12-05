# arm64 Tetragon source-position release frame experiment

Completed the frame-cause alternative for the sixteen named requests. Tetragon named cohort: 0/16 accepted before and 0/16 after; sixteen earlier refused observations remain in programs.tsv. Application-wide counts remain with the coordinator census. Zero loads and zero claims.

Saved, unlanded commits:
- bd5069dd69: Specialize arm64 helper stack position from reaching source states; reapplies 36cb783896 (+45/-2 production).
- 63fa188a2d: Reconstruct arm64 release intervals from source stack positions (+16/-6 production, one freeze-opening record).
Cumulative production change: three files, +61/-8. One record line opens the verification header through 2026-12-05 for this authorized task. The hooks ran. The candidates follow the faithful ISA interpreter sentence in kprog/docs/design.md:105. Each byte uses the same signed interval; tag updates additionally retain the nonempty-interval condition. Empty compiler barriers act on existing source positions before each comparison.

| Request | Retained 3ba0bd7e91 frame | Candidate 63fa188a2d frame | Comparison | Accesses below -512 |
| --- | ---: | ---: | --- | ---: |
| post-BZEDvA | 688 B | 640 B | different | 159 |
| post-JJoagQ | 688 B | 640 B | different | 163 |

The retained 4e8bb405a5 reference measured 664 B. Candidate frames remain above 512 B and receive no checker verdict. Each earlier verdict remains with its own B and source.

Both requests generated successfully. The generator automatically made a second attempt because the task commit occurred during attempt 1: its first attempt began at bd5069dd69 with the candidate header dirty, and its final attempt began and ended at clean 63fa188a2d. Each attempt is retained in generation-records.json and raw attempt-1/. bsame.py reports the same executable B between the two attempts for each request. Both final objects differ from the latest retained 3ba0bd7e91 objects. Four generation attempts yielded two distinct executable B objects and zero loads.

The deepest slot is now four bytes at -640: pre-frame slot 509 / post-frame slot 77 for post-JJoagQ, and pre-frame slot 514 / post-frame slot 77 for post-BZEDvA. Each has 21 machine references, including 13 stores. These slots contain provenance tags: immediate definitions include 0 (SCALAR), 1 (ABI) and 5 (MAP_PTR); other reaching definitions extract a tag nibble with AND 15. tag-values.json records each store and its reaching register definitions. The trace follows physical-register copies and terminates at the mask operations; it records the masked source rather than asserting a particular architectural register for every definition.

Native operation attribution: JJoagQ has paired source load at 0x6a8, ldp x8, x9, [x1, #8], and paired stack store at 0x6b0, stp x8, x9, [sp, #16]. BZEDvA has the corresponding operations at 0x6f8 and 0x700. frame-origins.json retains exact B accesses, machine copies and source locations; the source values are the provenance state used by these operations. The deepest values have shifted from the predecessor's release predicates to tag state.

Validation: git diff --check; two final successful generations; executable-section stack scans; bsame.py comparisons; LLVM post-frame/source-location analysis and physical-register reaching-definition analysis. No tests were added and no performance run occurred. No new-load verification-tool commit applies; gen.py came from task base 4c6eae6964.

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe6-20261205T053045Z. Raw logs, objects and analysis scripts: /workspaces/kprog-raw/atetframe6/. Compiler intermediates: /var/tmp/kprog-tmp/atetframe6/local-captured/. The worktree was removed. No production candidate landed.

Next step: start from saved 63fa188a2d (prerequisite bd5069dd69), then trace the masked tag definitions and their liveness through the paired native load/store operations above. Reduce the carried provenance-tag state while retaining the same source byte and pointer-tag semantics. Start in kprog/arm64/arm64_sim_local_bpf.h (tag read/write and paired-load/store macros), kprog/arm64/micro-prog/generate_micro_sim_proofs.py (source-state and liveness specialization), and this receipt's tag-values.json and frame-origins.json. Generate both still-unaccepted representatives, compare with these final objects, and load only a changed fitting B through the shared claim protocol; the other fourteen follow representative gains.

Blocker: both frames remain 128 B above 512 B; no named gain. Background jobs: none; no pending PID or expected finish time.
