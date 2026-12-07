Formal279 aligned logical flag stores and shift writeback proofs with the current Clight export.
Proof commits:
98c8896eb60a032befbb030d778442a366a608c0 — Align logical flag store proofs with current Clight temporaries (22 added / 22 removed proof lines).
3317045fb0754f23db5e5d6185f0afc1638a9c37 — Align shift writeback proofs with current Clight fragments (57 added / 57 removed proof lines).
Production source changes: 0. Proof changes: 79 added / 79 removed lines across two modules.
Logic-store pointer temporaries: CF 204 -> 196, ZF 203 -> 195, SF 202 -> 194, OF 201 -> 193, PF 200 -> 192.
Writeback fragments: ALU_REG_104..111 -> ALU_REG_114..121; ALU_REG_116 -> ALU_REG_123. RSP/cell/tag/table pointer temporaries: 168/169 -> 166/167; 166/167 -> 164/165; 164/165 -> 162/163; 146/145 -> 144/143.
All 27 logic-store and 200 writeback declaration names remain. The 30 changed signatures contain only exported fragment or temporary identities; all other hypotheses, conclusions and transition counts remain. signature-comparison.json records old/new statements and temporary exclusions. New axioms / unfinished proofs: 0 / 0.
Targeted logic-store module build passed at 17:30:43Z. Targeted writeback module build passed at 17:31:35Z. The ten logic-store and 32 writeback errors from formal278 are resolved.
make check started at 2026-12-07T17:32:04Z on source commit 3317045fb0754f23db5e5d6185f0afc1638a9c37, CPUs 16-19, LEAN_NUM_THREADS=2. It is still running as PID 1830290 (make PID 1830294); expected completion within several minutes. Raw log: /workspaces/kprog-raw/formal279/check-build.log; final status: /workspaces/kprog-raw/formal279/check-status.json.
First observed full-check failure: KProgFormal/ClightRefinement/X86LogicFlagOrder.lean:146:30, application type mismatch. cf_internal now writes _t'196 while the ordering proof's cfLe names the earlier pointer temporary. check-failure.json is the observed snapshot while the complete build continues.
Inventory before -> after (modules/declarations): Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. These are declaration counts. O1/O2/O4 remain 4/1/1 -> 4/1/1.
Compared 571 application-source hashes and six scoped-witness hashes: 0 / 0 changes. Retained OTel 1/1 and Tracee 4/4 verdicts stay recorded. New B generations / comparisons / loads: 0 / 0 / 0.
No task worktree was created: the prompt directs proof-only edits and csub/commit.sh commits in the shared tree.
Exact next step: read the completed check-status.json and summarize all errors in check-build.log, then align X86LogicFlagOrder.lean starting with cfLe and cf_internal's composition at line 146; follow the current logical flag pointer temporary writes without changing semantic hypotheses, conclusions or transition counts. Keep the current check's first failure and final status as its own record.
Blocker to a passing full check: the dependent logical flag ordering proof still names earlier exported temporaries.
Evidence: kprog/results/verify-tasks/formal279/; raw stages: /workspaces/kprog-raw/formal279/.
