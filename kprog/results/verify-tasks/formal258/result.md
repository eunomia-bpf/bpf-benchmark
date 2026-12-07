580abbf5d1353becb452e03a7ae7d9c6762d2b6f — Use entry-relative stack cells in the REP frame oracle.
Production changes: 0 lines. Formal harness: 5 added / 4 removed lines. Lean sources unchanged.
Predecessor make check: PID 814968, exit 2, source 9b44525ce9eae4b3ba486a5c5fb9482e4051511e; finished 2026-12-07T01:12:33Z.
First terminal failure: kprog/formal/Makefile:188, executing build/test_x86_rep_memory_frame_host; exit 1.
Fixture RDX/RSI/RDI stack cells now hold signed entry-base offsets; all existing comparisons remain.
Focused sanitized comparison: PID 836553, exit 1; width=8 count=0 profile=4 seed=0 flags=0 r=6, at kprog/formal/oracles/test_x86_rep_memory_frame_host.c:72.
Raw expected RSI offset: 0xfffffffffffffa80 (-1408). Raw observed RSI: 0x7ffd1296a670 (materialized arena pointer); both tags are 4.
First production obligation: kprog/formal/c/VerifierLoopShaping.h:199 materializes RSI; lines 215-217 write the materialized pointer back into its stack-tagged cell.
Application proof inventory (modules/theorems), before -> after:
Cilium 571/4798 -> 571/4798.
BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Existing theorem names retained; added theorems 0; added proof placeholders 0.
All 14 migrated proof-module hashes match their retained manifest; no Lean source changed since the preceding check source.
Focused run used the committed fixture contents except for the explanatory comment added before committing; focused-status.json retains its original parent revision, migration.patch identifies the change.
Exact next step: production-scoped REP task preserves entry-relative RSI/RDI cell values on writeback, including zero count, and checks the focused REP oracle before one full make check.
Blocker: remaining obligation is production code; formal258 permits proofs and fixtures only. No further full check was started after the focused failure.
Background jobs: none. Raw evidence: /workspaces/kprog-raw/formal258/; predecessor full log: /workspaces/kprog-raw/formal257/check-build.log.
Formal-only task: bytecode generation, bsame comparison, guest loads and task-worktree landing do not apply. Retained bytecode verdicts unchanged.
