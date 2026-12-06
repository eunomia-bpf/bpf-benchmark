Arm64 Tetragon post-JJoagQ, 2026-12-06

Measured missing dependency: actual pre-allocation MIR block 6969, line 68753, defines r0 with ADD_ri r0, 320. That definition reaches block 7019, line 69258, STD r0, %stack.380, 0 (component 454278; the arena-index spill mapped at offset 160). Line 70541 reloads it; line 70542 copies r0 to r1; line 70543 is an empty tied-register identity with both !512564 and debug-location !512561. The former alternative suffix matcher rejected their combination and replaced r1 with an independent implicit-definition node. The correction accepts those two ordered MIR suffixes together and retains the input-to-output relation. All 880 empty identities in this MIR carry both suffixes.

The actual MIR analysis changes component 454278 from scalar/context_tag=true/false to true/true; externalized components change 33 -> 25. Instruction evidence is dependency-evidence.json, reaching-definitions.json and index-component.json. The original MIR build product is /var/tmp/kprog-tmp/atetframe140/diagnostic.before.mir. The source P, checker and runtime semantics are unchanged.

Candidate commits, saved in the repository object store and not yet landed:
2dfd1bd267 Restore saved arm64 interval-dependency lowering chain (92268f8d6e on current master).
396d8160ad Preserve tied-register dependencies with metadata and debug locations (production matcher, focused regression and freeze evidence).

The new regression fails with the former matcher and passes with the correction. Six related modules pass 31 tests; the focused module passes 10. Proof and logs are retained in this receipt. No new checker verdict exists at receipt creation.

Named request counts before -> after: Tetragon 0/1 -> 0/1 pending generated B. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. The prior B at ceda645e53 retains its indexed refusal, B118668 after 4,564 processed, frame 400 bytes. The reference B at 35469e8a63 retains 5,244,508 processed at B10094. Whole-application totals belong to the coordinator census.

Running detached jobs: generation PID 752198, pipeline PID 752199, finalizer PID 753949. Expected outputs are /workspaces/kprog-raw/atetframe141/candidate-gen/, pipeline-state.json, layout.json, comparison.txt, claim.json, load-results.json, vlog.txt and worktree-finish.json. Expected completion by approximately 09:02 UTC; the pipeline has a 1,600-second deadline and finalizer enforces worktree disposal. Generation uses CPUs 8-19 and the 6 GiB limit; the 16 GiB Spark guest load runs outside that limit. The pipeline compares with atetframe138 through bsame.py, stops at same B or retained/busy claim, and loads a changed reserved B once. The finalizer lands a named acceptance, otherwise saves and drops the candidate, and commits the completion receipt.

Exact next step: read pipeline-state.json and worktree-finish.json. If generation and one-load verification complete with acceptance, confirm the recorded landing and continue the other fourteen refused requests. Otherwise read the generated B verdict or generation error and continue from saved 396d8160ad; never repeat an indexed B load. No external blocker is established. This session ends because the measured cause is recorded and only background generation remains.

Background completion: {'state': 'complete', 'verdict': 'refused', 'detail': 'one indexed stock-checker load'}; worktree drop exit 0. Named Tetragon 0/1 -> 0/1. Exact next step: Read the final pipeline state and new B verdict; continue the measured compiler dependency problem from saved 396d8160ad without repeating its B load.
