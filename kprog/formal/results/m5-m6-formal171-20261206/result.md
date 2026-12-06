Proof-only second-byte metadata result migration.
9463bacc24ae88bc13c677bd27f8ce0747dd98b9 Migrate the second-byte metadata result proof to the current tag dispatch (proof only; production 0).
bc68752b2c40fb9485802421a17afe89acbe1f51 Migrate the second-byte writer-ready proof to the current width gate (proof only; production 0).
All 52 prior theorem names remain. Focused builds pass.
Cilium modules/theorems 570/4780 -> 570/4780. BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0. Scoped O1/O2/O4 4/1/1 -> 4/1/1.
The current metadata dispatch derives scalar tag0 from the loaded tag6 and copies it into the load tag; source_run takes 28 steps and finish takes one. The writer-ready proof reaches the current width-one skip continuation in 36 steps.
Ordered confirmation statuses: {"closure": 1, "full": "not started", "check": "not started"}.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondWrite.lean:128:16: Application type mismatch: The argument
Exact next step: migrate Arm64CiliumCallerConfigByteSecondWrite.execute at line 128. Its former 95-step composition expects SecondWriterReady.execute to reach a helper Callstate; that theorem now follows the actual width-one gate to Sskip. Follow Arm64CiliumCallerConfigByteWriterCall and the first-byte Write/FaultExit pattern to extract the current second-byte writer call and continuation, retain every theorem name, build and commit the migrated boundary, then resume closure, full lake build and make check in order.
Production changes 0; generated B 0; B comparisons 0; checker loads 0; timing runs 0. No task worktree was needed for proof-only shared-tree changes.
Active background PIDs: []. Expected outputs: /workspaces/kprog-raw/formal171/{closure,full,check}.log and .rc. Expected finish: first failing obligation or ordered-stage completion; no duration assumed.
Logs and scripts: /workspaces/kprog-raw/formal171. Receipt: kprog/formal/results/m5-m6-formal171-20261206.
