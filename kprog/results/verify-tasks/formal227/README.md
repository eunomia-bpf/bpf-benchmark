MOV STP alignment proof migration

The alignment proof now uses the exported stack-read temporary _t'14433 in its mask, evaluation premise, result environment and frame statement. The focused build passed with all 20 theorem names preserved.

Full make check at 4a213da9b55e89493cce565e4d6947f079a07aba exited 2 at Arm64CiliumCallerMOVSTPMemOffset.lean:21:2. The direct dependent expects a different exported statement prefix.

The inventory records Cilium 571 modules/4793 theorems before and after; the five other applications have 0/0. Scoped O1/O2/O4 remains 4/1/1. Production code and scoped witness sources are unchanged.

check-status.json records the diagnostics; focused-evidence.tar.gz retains the build logs, scripts and binding probe. result.md names the next migration step.
