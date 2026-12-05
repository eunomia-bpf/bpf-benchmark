# Exported operand and caller proof migration

Seven named modules pass focused Lean checks (7/7), lean -j1 under taskset -c 16-19 with an 8 GiB limit. Seven proof commits are pushed on master; proof delta +13/-13. Production changes 0, added admissions 0, new declarations 0, generated B 0, checker loads 0, timing runs 0.

MUL dispatch uses exported temporaries 2946..2958. The STACK GPR reader takes 92 steps; its RHS composition takes 119. Scalar LHS takes 86 and immediate evaluation takes 114. Both MOVK call compositions take 207. Both helper-context compositions resume at exported successor fragment 9485. Semantic premises, effects and imported boundaries are preserved.

Application-named proof inventory (modules/declarations), before -> after:
Cilium: 568/4727 -> 568/4727
BCC: 0/0 -> 0/0
Katran: 0/0 -> 0/0
OTel: 0/0 -> 0/0
Tetragon: 0/0 -> 0/0
Tracee: 0/0 -> 0/0
Application acceptance counts are unchanged by this proof-only step; no application census was run.

O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; all six witness source hashes match. New complete obligations: 0/0/0. M5 remains open pending package checks and the full obligation-scope audit. M6: 662/662 retired paths absent, 1240/1240 frozen hashes match, 140 canonical headers retained; additional removals 0. Existing pushed cleanup-log.md:393 retirement entries apply.

Proof commits:
c15b58d9b9d32070c0b9dcf21997a0dc33887c68 Align Arm64MulDispatch with current exported execution
f97ec704c947033905f54e67ffb97de4f95f6cae Align Arm64AddRegisterOperands with current exported execution
a88d3f6ee3da9013bd6a4c60d85c72e5d3fbafc3 Align Arm64AddImmediateOperands with current exported execution
89368155e6da0a4700eb6ca35c62bde029304035 Align Arm64ProgramEntryMovKeepRights with current exported execution
086ba23df65c4582abbe9a8e6767342659d0069c Align Arm64ProgramEntryMovNative with current exported execution
191b066992ae111267472e2af239f505edb2dcb0 Align Arm64CiliumCallerMOVHelperSetup with current exported execution
41ef1969b415e63912e00d55546c034992038bc6 Align Arm64CiliumCallerHelperEntry with current exported execution

Package driver PID 789524; started 2026-12-05T11:32:36Z; estimated finish 2026-12-05T12:32:36+00:00. LEAN_NUM_THREADS=2; taskset -c 16-19; lake build then make check.
Logs: /workspaces/kprog-raw/formal118/full-next.log and /workspaces/kprog-raw/formal118/check-next.log.
Completion files: full-next.rc, check-next.rc and next-end.txt. Source snapshot: next-source.txt. Driver: next.sh.

Exact next step: read the completion files and the first error context in the matching log. Migrate the first failing module to its current checked dependency, focused-check and commit each passing module. If both commands pass, audit remaining M5 obligation scope against /workspaces/.agent-state/kprog-lanes/formal/prompt.md; scoped 4/1/1 witnesses remain distinct from complete obligations. Start from kprog/formal/results/m5-m6-operand-caller-20261205/{checks.json,verified-sources.json,obligation-recount.json,m6-audit.json,background.json}.

Existing dirty m5-cilium-caller-export/packaging.json was preserved. Full package checks are the next dependency boundary.
