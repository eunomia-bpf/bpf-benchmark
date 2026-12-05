# Formal linked call, warm reader and caller defaults migration

Three named proof modules pass focused Lean checks (3/3), lean -j1 under taskset -c 16-19. Three proof commits are pushed on master; proof delta +10/-10. Production changes 0, added admissions 0, new declarations 0, generated B 0, checker loads 0, timing runs 0.

Linked MOVK call statements now compose the checked 204-step dependency. Warm stack-reader statements compose the checked 72-step dependency. Caller defaults identify the current exported successor fragment 9497, extracted after the nine default assignments. Imported boundaries and semantic premises are unchanged.

Application-named proof inventory (modules/declarations), before -> after:
Cilium: 568/4727 -> 568/4727
BCC: 0/0 -> 0/0
Katran: 0/0 -> 0/0
OTel: 0/0 -> 0/0
Tetragon: 0/0 -> 0/0
Tracee: 0/0 -> 0/0
Application acceptance counts were unchanged by this proof-only step; no application census was run.

O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; all six witness source hashes match. New complete obligations: 0/0/0. M5 remains open pending package checks and the full obligation-scope audit. M6: 662/662 retired paths absent, 1240/1240 frozen hashes match, 140 canonical headers retained; additional removals 0. Existing pushed cleanup-log.md:393 retirement entries apply.

Proof commits:
421d6517511ee36a1c02434e0cdb6fe26ced10d4 Follow the checked MOVK execution length in the linked call
5e057d2b696ff3868abe67c424aefa328bfbe3b0 Follow the checked warm stack-reader execution length
91c1937340db81624d25ab9419731e5a2e769bfc Bind caller defaults to the current exported source successor

Package driver PID 760084; started 2026-12-05T10:57:25Z; estimated finish 2026-12-05T11:57:25+00:00. LEAN_NUM_THREADS=2; taskset -c 16-19; lake build then make check.
Logs: /workspaces/kprog-raw/formal115/full-next.log and /workspaces/kprog-raw/formal115/check-next.log. Completion files: full-next.rc, check-next.rc and next-end.txt. Source snapshot: next-source.txt. Driver: next.sh.

Current package statuses: {"full-next": "running or pending", "check-next": "running or pending"}.

Exact next step: read the completion files and the first error context in the matching log. Start from the module and line in that diagnostic; migrate its current exported dependency, focused-check and commit each passing module. If both commands pass, audit remaining M5 obligation scope against /workspaces/.agent-state/kprog-lanes/formal/prompt.md and record package closure without equating scoped 4/1/1 witnesses with complete obligations. Start with kprog/formal/results/m5-m6-linked-call-defaults-20261205/{checks.json,verified-sources.json,obligation-recount.json,m6-audit.json,background.json}.

Observed package diagnostics at receipt:
error: KProgFormal/ClightRefinement/Arm64MovKeepWordRights.lean:92:2: Type mismatch: After simplification, term
error: KProgFormal/ClightRefinement/Arm64MovKeepWordCall.lean:84:2: Type mismatch: After simplification, term
error: KProgFormal/ClightRefinement/Arm64MovImmediateOrdinaryFrame.lean:75:31: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64AddOperandReads.lean:95:4: Type mismatch
error: KProgFormal/ClightRefinement/Arm64AddOperandReads.lean:95:4: Type mismatch

The pre-existing dirty m5-cilium-caller-export/packaging.json was preserved.
