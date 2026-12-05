Proof-only closure migration: checked vector-stage annotation committed and pushed.
0342a8433b83b221d0f7a9b2b320b0dbedf1db15 Mark exported clobber vector stage noncomputable
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Runtime changes 0; new admissions 0; generated B 0; checker loads 0.
O1/O2/O4 retained scoped witnesses: 4/1/1.
M6: 662 retired paths; 0 present; 1240 frozen files; 0 changed.
Inherited closure exit 1; first error Arm64ClobberVectorsComplete.lean:14:4. Corrected by the noncomputable stage annotation; focused build exit 0.
Checks: vectors=0; closure=1; full=None; check=None.
Ordered confirmation PID 303884; stage full; exited; expected finish approximately 2026-12-05T22:26:38.142469+00:00.
Next observed obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerEntryScalars.lean:45:113: Type mismatch.
Next step: Read /workspaces/kprog-raw/formal145/closure.rc and closure.log. Closure then runs the full Lake build and make check in order, retaining full.rc, full.log, check.rc and check.log. On failure fix the first reported module at its first error, run its focused build and commit the checked proof. Once all three pass, derive LR and word/tag execution from the actual generated inline LINK caller, source environment and allocation, keeping the addressing array and borrowed pointer table as distinct heaps.
Receipt: kprog/formal/results/m5-m6-formal145-20261205.
