# xlimit44: stack-backed component capacity

Candidate 7afaa61ef0 extends component-remainder lowering to stack-backed capacities and restores 0f70d78377's native unsigned subtraction guards. Candidate 1c0811b8ed places each capture after its native entry label. The candidates remain in the task worktree and are not landed.

Tracee post-g3rXmG: before 0 accepted / 1 refused; after recorded 0 accepted / 1 refused, with the candidate verdict pending. Other applications: zero generation and zero loads.

The matcher recognizes 14 captures for the capacity slot at rsp+8. It proves the checked capture dominates the final subtraction; all reaching reloads name the same stack slot and have identical reaching-store sets; no intervening capacity-slot or stack-pointer write occurs; and the copy bound is the checked request minus one. The existing component form preserves u32 subtraction bits and native flags. Four negative matcher cases and 343 modular arithmetic triples passed. Production changes: +153/-25 lines; freeze-open evidence: +3 lines.

Generation and the comparison/load pipeline run at 1c0811b8ed0774835d2e24a549d5e75c542712c5 in /var/tmp/kprog-worktrees/kprog-xlimit44. Driver PID 51601; current phase generation; estimated completion 2026-12-05T17:52:55.767973+00:00. The generation process alone has the 6 GB limit. The pipeline compares with xlimit43/gen using bsame, claims the changed B, performs its first load outside that limit, and adds its verdict. Outputs: /workspaces/kprog-raw/xlimit44/candidate-state.json, generate.log, frame-evidence.json, candidate-verdicts/, and pipeline.log.

The initial compilation was stopped before any load to correct entry-label placement; its logs are retained in initial-generation/. No initial B verdict was produced.
