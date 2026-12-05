# Exported proof closure migration

Proof-only closure migration: two modules checked, committed and pushed.
a401bd3bf983a40fdc061f6a66fda60ae0fa1245 Mark exported clobber proof definitions noncomputable
e5799f09e3eac5d486871e975c2fa5ebe9154beb Select the current exported Cilium LINK source part
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Proof changes +4/-4; runtime changes 0; new admissions 0; generated B 0; checker loads 0.
O1/O2/O4 retained scoped witnesses: 4/1/1.
M6: 662 retired paths; 0 present; 1240 frozen files; 0 changed.
Focused checks: clobber=0; linksite=0. Inherited closure=1; inherited full/check not started.
Current closure: running; PID 246959; /workspaces/kprog-raw/formal143/closure.log and closure.rc; expected finish approximately 2026-12-05T21:34:21.799010+00:00.
Remaining: closure, full Lake build and make check. First failing obligation: Arm64ClobberReleaseTagComplete.lean:38:12 and :49:12; exported release-tag temporaries require noncomputable annotations.
Next step: First failing obligation: KProgFormal/ClightRefinement/Arm64ClobberReleaseTagComplete.lean:38:12 (prepared) and :49:12 (advanced) require noncomputable annotations for exported release-tag temporaries. Once the closure process exits, make that proof-only correction, run its focused Lake build and commit the module. Read /workspaces/kprog-raw/formal143/closure.rc and closure.log. On failure fix the first reported module at its first error and commit that checked proof. On closure success start setsid nohup bash /workspaces/kprog-raw/formal143/full.sh > /workspaces/kprog-raw/formal143/full-launch.log 2>&1 < /dev/null &; it runs the full Lake build then make check after build success. Record both exit codes. When all three stages pass, take the next formal todo item: derive LR and word/tag execution from the actual generated inline LINK caller, source environment and allocation; keep the addressing array and borrowed pointer table as distinct heaps.
Receipt: kprog/formal/results/m5-m6-formal143-20261205.
