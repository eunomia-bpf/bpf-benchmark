# arm64 Tetragon register-tag frame experiment

Completed the frame-cause alternative for the sixteen named requests. Tetragon named cohort: accepted 0/16 before and 0/16 after; sixteen earlier refused observations remain in programs.tsv. Application-wide counts remain with the coordinator census. Zero checker loads, zero claims and zero new verdicts.

Saved production candidates:
- 6144f06052: Specialize arm64 helper stack position from reaching source states (reapplies bd5069dd69).
- a77a4b697d: Reconstruct arm64 release intervals from source stack positions (reapplies 63fa188a2d).
- 79239da70d: Store arm64 register provenance in a byte aggregate (+52/-3 production, one freeze-opening record).

The final candidate follows kprog/docs/design.md:105, the faithful ISA interpreter specialized to the target program. Its BPF-only volatile 31-byte aggregate retains the complete tag byte and existing accesses. The source interpreter retains its register-local representation. The focused layout check passed for all 31 registers and all 256 byte values, through both direct and indexed accesses, in the native and BPF-layout variants.

| Request | Retained 63fa188a2d frame | Candidate 79239da70d frame | B comparison | Accesses below -512 |
| --- | ---: | ---: | --- | ---: |
| post-BZEDvA | 640 B | 1024 B | different | 1494 |
| post-JJoagQ | 640 B | 1024 B | different | 1316 |

Both representatives generated successfully once with the corrected conditional layout. The initial layout attempt ended in a frontend error before producing B; its output remains under packed/gen. generation-records.json associates the two final objects with their generation source identity and committed production header. No generation changed source during its run.

The predecessor's deepest four-byte slots (BZEDvA 514, JJoagQ 509) hold merged provenance tags carried with x8 and x9 from paired native loads to paired stack stores. The masked definitions are nibble extractions from the packed source-stack tag array at pre-frame slot 1; masked-origins.json retains both machine-block chains. Source load/store PCs are BZEDvA 0x6f8/0x700 and JJoagQ 0x6a8/0x6b0.

The aggregate candidate's deepest slots are eight bytes at -1024: JJoagQ pre-frame 598, BZEDvA pre-frame 603. Each has four references, including two stores of the derived address r1-4088. Their reads occur for P's ldr w9, [x19, #8], at JJoagQ 0x1b84/0x1c44 and BZEDvA 0x1bc4/0x1c84. frame-origins.json retains the exact definitions, source locations, B positions and stack objects.

Validation: diff checks, hooks, focused full-byte tag-layout check, two successful final generations, executable-section frame scans, bsame.py against both retained predecessor objects, post-frame slot analysis and source attribution. An initial source-attribution script used the predecessor output suffix; the corrected origins.py completed successfully. No performance run occurred. No new-load verification-tool commit applies; gen.py came from task base 1b557a50c6.

Next step: restore the two prerequisite candidates from the saved worktree, starting at a77a4b697d's production header, and reduce the paired-load temporary tag merges instead of making all architectural register tags volatile. Start at ARM64_SIM_L_PAIR_MEM_STEP and its __a64_pm_t0/__a64_pm_t1 values in kprog/arm64/arm64_sim_local_bpf.h, using masked-origins.json and the predecessor frame-origins.json to follow the source load/store pairs. Measure both representatives after the change; compare changed B with these retained objects and use claim/load/add only for fitting B. The other fourteen follow representative gains.

Blocker: both current frames exceed 512 B by 512 B. No named gain and no production landing. Raw outputs and scripts remain in /workspaces/kprog-raw/atetframe7/. Background jobs: none; no pending PID or expected finish time.

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe7-20261205T055458Z; removed after saving the three candidate commits.
