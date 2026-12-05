# Formal dependent run lengths and entry-scalar migration

Five named proof modules pass focused Lean checks (5/5), lean -j1 under taskset -c 16-19 with an 8 GiB limit. Five proof commits are pushed on master; proof delta +6/-6. Production changes 0, added admissions 0, new declarations 0, generated B 0, checker loads 0, timing runs 0.

The MOVK rights, word-call and ordinary-frame statements compose the checked 204-step dependency. The zero-register reader includes its final return transition and takes 56 steps. Entry scalars identify exported successor fragment 9485 after the SP and is_xdp assignments. Imported boundaries and semantic premises are unchanged.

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
07810499cfdbadcc1ddbbca678ecf61bb451cdb4 Follow the checked 204-step MOVK execution in Arm64MovKeepWordRights
c16860e8586c03e1d12c551fa79f56cda9da6d4a Follow the checked 204-step MOVK execution in Arm64MovKeepWordCall
e7cde9708e1e1468d9cc03c96b52a69488dc1924 Follow the checked 204-step MOVK execution in Arm64MovImmediateOrdinaryFrame
5bb74231a75a382ffec1b66736a3a4becdaf860d Follow the exported 56-step zero-register read
e61302e0d5a4b9c83a7f80ba1e34a5d8e00a235a Bind entry scalars to the current exported successor

Package driver PID 770118; started 2026-12-05T11:08:40Z; estimated finish 2026-12-05T12:08:40+00:00. LEAN_NUM_THREADS=2; taskset -c 16-19; lake build then make check.
Logs: /workspaces/kprog-raw/formal116/full-next.log and /workspaces/kprog-raw/formal116/check-next.log. Completion files: full-next.rc, check-next.rc and next-end.txt. Source snapshot: next-source.txt. Driver: next.sh.
Current package statuses: {"full-next": "running or pending", "check-next": "running or pending"}.

Exact next step: read the completion files and the first error context in the matching log. Start from that module and line; migrate its current exported dependency, focused-check and commit each passing module. If both commands pass, audit remaining M5 obligation scope against /workspaces/.agent-state/kprog-lanes/formal/prompt.md and record package closure without equating scoped 4/1/1 witnesses with complete obligations. Start with kprog/formal/results/m5-m6-word-entry-20261205/{checks.json,verified-sources.json,obligation-recount.json,m6-audit.json,background.json}.

Unrelated existing dirty paths, including m5-cilium-caller-export/packaging.json, were preserved. Full package checks remain the dependency boundary for the next session.
