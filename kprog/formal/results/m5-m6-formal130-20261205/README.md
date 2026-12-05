# Exported memcpy stack-route migration

Pushed 8b56eb291c35bd4b080b0dafda09d714a93f0e62 Prove the exported memcpy tag guard and stack route; proof +39/-33.

Focused Lean check stack3 exit 0, 434 jobs. The stack route executes 22 transitions. Direct dependency check exit 1.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Acceptance counts unchanged.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}. M5 remains open pending closure and full build/check.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Blocker: error: KProgFormal/ClightRefinement/Arm64MemcpyPointerRoute.lean:70:109: Type mismatch

Next step: Migrate Arm64MemcpyPointerRoute.lean at ordinary_source line 70: extract the R0 read from current Arm64MemcpyStackRoute.afterSp instead of exported statement 33; use actual pointer-copy temporary _t'26 and inspect the actual root/slot/word setters. Check and commit this module, then adapt Arm64MemcpyDestinationRoute: remove stack_binding and the deleted arm selector, use the tag-four precondition of StackRoute.execute, add _t'71 separation to StackRoute.kept calls, and recompute composed transition counts (ABI prefix 117; stack route 22). Preserve formal129/flagmemory-pending.patch until dependencies pass. Rerun closure, then start formal130/full.sh detached when closure passes.

Background jobs: {}

Receipt: kprog/formal/results/m5-m6-formal130-20261205/.
