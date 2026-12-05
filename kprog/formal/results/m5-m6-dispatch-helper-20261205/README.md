# Exported dispatch and caller proof migration

Three named proof modules pass focused Lean checks (3/3), lean -j1 under taskset -c 16-19 with an 8 GiB limit. Three proof commits are pushed on master; proof delta +10/-10. Production changes 0, added admissions 0, new declarations 0, generated B 0, checker loads 0, timing runs 0.

ADD dispatch uses exported temporaries 2954..2958 in both width cases. The fixture MOVK entry call composes 1+204+2=207 steps. Helper-context setup resumes at exported successor fragment 9485. Semantic premises, effects and imported boundaries are preserved.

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
e393bafe1b5ec74c6ecfb83072ad7c69cc96d0d8 Bind ADD dispatch temporaries to exported Clight identifiers
9d1afea6bb68cf8557446820c6a8d03dbc96905e Follow the checked 207-step MOVK entry call
0260a69f6d3fd08fbeaf3e9819f67760ebfffa4b Bind helper-context setup to the current exported successor

Package driver PID 779841; started 2026-12-05T11:19:26Z; estimated finish 2026-12-05T12:19:26+00:00. LEAN_NUM_THREADS=2; taskset -c 16-19; lake build then make check.
Logs: /workspaces/kprog-raw/formal117/full-next.log and /workspaces/kprog-raw/formal117/check-next.log.
Completion files: full-next.rc, check-next.rc and next-end.txt. Source snapshot: next-source.txt. Driver: next.sh.

Exact next step: read the completion files and the first error context in the matching log. Migrate the first failing module to its current checked dependency, focused-check and commit each passing module. If both commands pass, audit remaining M5 obligation scope against /workspaces/.agent-state/kprog-lanes/formal/prompt.md; scoped 4/1/1 witnesses remain distinct from complete obligations. Start from kprog/formal/results/m5-m6-dispatch-helper-20261205/{checks.json,verified-sources.json,obligation-recount.json,m6-audit.json,background.json}.

Unrelated existing dirty paths, including m5-cilium-caller-export/packaging.json, were preserved. Full package checks are the next dependency boundary.
