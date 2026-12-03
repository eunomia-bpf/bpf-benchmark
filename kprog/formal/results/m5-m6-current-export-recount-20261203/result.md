# formal74 handoff

Pushed proof change: 3ba48a203b0f47c55030c7f8f55e6f6354f9459b
Mark exported-program proof definitions noncomputable after Clight packaging.
Production +0/-0; proof metadata +24/-0; theorem statements and bodies unchanged.

Application-named modules/declarations before -> after:
Cilium 568/4717 -> 568/4717.
BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 witnesses 4/1/1, new complete obligations 0/0/0.
Source scan: 309 native-step signatures, 204 with Clight transitions, 262 modules.
All 662 retired paths absent; all 1240 frozen hashes match; new removals 0.

Predecessor lake build exit 1 and make check exit 2, no memory cutoff.
Eight source failures are recorded in predecessor-failures.json.
Six noncomputable dependencies have the proof metadata change above.
Two remaining bindings:
- kprog/formal/KProgFormal/ClightRefinement/X86ShiftLeftSite.lean:42:
  statement s_x86_sim_inline_arm_ALU_REG_60 now selects another expression;
  bind the original ALU call/resume proof to its actual current exported statement.
- kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigHalfCopy.lean:21:
  source-shape extraction from s_trusted_arm64_arm64_sim_xdp_1458 must follow
  the current label30 halfword reader to its real EF_memcpy 2 1 builtin.

Active driver PID 3015148; Lake PID 3015152.
At the snapshot, Arm64NopDeclarations compiler PID 3015229 is active;
Arm64Nop PID 3015231 waits on the existing compiler lock.
Expected focused finish: 2026-12-03 23:00Z, estimate from the prior declaration check; dependent modules can extend it.
Consume /workspaces/kprog-raw/formal74/focused.json and focused.log first.
Exact next step: finish these six focused module checks, repair any newly
reached binding, then the two current-source sites above, full lake build,
make check, and the remaining operation-to-certificate/domain census.
Start from /workspaces/kprog-raw/formal74/build.sh and the committed recount
kprog/formal/results/m5-m6-current-export-recount-20261203/recount.py.
M5/M6 final passing-build closure remains open. No verifier or timing run.
