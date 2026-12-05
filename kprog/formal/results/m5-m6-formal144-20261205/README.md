Proof-only closure migration: checked modules committed and pushed.
30f83f3e8fba48fa1d97ac8cdc2bcd4e47cbfc92 Mark release-tag proof temporaries noncomputable
8e5feb0a3fdd20ce01f6e91b3b5860e72cf09c30 Select current exported Cilium table initializer parts
ee5973c350e42112cd8a617ae939684ffb7126f6 Select the current exported Cilium first table row
f2e4ddb3af98241ade10a4e03e6fcb47319a4a6f Mark exported clobber register stage noncomputable
1577d1a897a4a2fddf54d56fcd0f9fe18a580c53 Follow the current exported Cilium defaults continuation
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Runtime changes 0; new admissions 0; generated B 0; checker loads 0.
O1/O2/O4 retained scoped witnesses: 4/1/1.
M6: 662 retired paths; 0 present; 1240 frozen files; 0 changed.
Checks: clobber=0; tables=0; initializers=0; register=0; defaults=0; closure-1=1; closure-2=1; closure=None; full=None; check=None.
Ordered confirmation PID 299604; stage closure; running; expected finish approximately 2026-12-05T22:20:13.816625+00:00.
Previous closure first reported obligation: Arm64ClobberRegisterComplete.lean:13:4; corrected by the committed noncomputable stage annotation and focused build exit 0. Next reported obligation: Arm64CiliumCallerDefaults.lean:57:69; corrected by the committed current continuation equality and focused build exit 0.
Next step: Read /workspaces/kprog-raw/formal144/closure.rc and closure.log for the current ordered confirmation on all five committed proof fixes. On failure fix the first reported module at its first error, run its focused build and commit the checked proof. The ordered confirmation runs the full Lake build after closure success and make check after full-build success; read full.rc and check.rc and retain each stage log. When all three pass, derive LR and word/tag execution from the actual generated inline LINK caller, source environment and allocation, keeping the addressing array and borrowed pointer table as distinct heaps.
Receipt: kprog/formal/results/m5-m6-formal144-20261205.
