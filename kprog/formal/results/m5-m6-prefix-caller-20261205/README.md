# Prefix and caller proof migration

Five named modules pass focused Lean checks (5/5), lean -j1 under taskset -c 16-19 with an 8 GiB limit. Five proof commits are pushed on master; proof delta +20/-20. Production changes 0, added admissions 0, new declarations 0, generated B 0, checker loads 0, timing runs 0.

ADD immediate and register prefix compositions take 153 and 288 steps. MUL scalar LHS, RHS, zero-register reader and addend compositions take 110, 105, 56 and 63 steps. Compare dispatch uses exported temporaries 2937..2958. The caller ABI base starts at exported successor fragment 9485. Semantic premises, effects and imported boundaries are preserved.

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
918ca2d97ee0c273194dbf3fa86e111e498fa8b4 Align Arm64AddImmediatePrefix with current exported execution
66aa0f34826ae7ad79e3f8db4f5f50c8f955ced9 Align Arm64AddRegisterPrefix with current exported execution
87fcee2ae2d2dcc7ee41ec733f1aaa184767f9e4 Align Arm64CompareDispatch temporaries with exported handlers
f47661e03ffd43da7a50281ac0f2e6bc10ff239e Bind caller ABI base proof to current exported fragment
f985acaf2703662257d43fea601792470d1c4df3 Align MUL operand proof counts with current register reader

Package driver PID 798693; started 2026-12-05T11:42:14Z; estimated finish 2026-12-05T12:42:14+00:00. LEAN_NUM_THREADS=2; taskset -c 16-19; lake build then make check.
Logs: /workspaces/kprog-raw/formal119/full-next.log and /workspaces/kprog-raw/formal119/check-next.log.
Completion files: full-next.rc, check-next.rc and next-end.txt. Source snapshot: next-source.txt. Driver: next.sh.

Exact next step: read the completion files and the first error context in the matching log. Migrate the first failing module to its current checked dependency, focused-check and commit each passing module. If both commands pass, audit remaining M5 obligation scope against /workspaces/.agent-state/kprog-lanes/formal/prompt.md; scoped 4/1/1 witnesses remain distinct from complete obligations. Start from kprog/formal/results/m5-m6-prefix-caller-20261205/{checks.json,verified-sources.json,obligation-recount.json,m6-audit.json,background.json}.

The existing dirty m5-cilium-caller-export/packaging.json was preserved. Full package checks are the next dependency boundary.
The first MUL focused attempt reported a 62 versus 63 step mismatch; focused-attempts.json retains that diagnostic, and the final log records the passing composition.
