Proof-only second-byte post-index and provider composition migration.
dbbb44f27bda9d651188dd121ea9b2bf07e2a9cb Migrate second-byte post-index extraction and exit continuation (production 0).
b95ebf58d1ac352d964b30b678c31b64854bd575 Compose the current second-byte pointer provider boundary (production 0).
All 11 existing theorem names remain across the two migrated modules; no theorem names added.
Post-index uses SecondWriterCall.post and tail, temporary t930 and the zero-fault premise: 12 post-index steps, 18 exit steps. Provider composes 66 pointer-resolution steps, one null-comparison step and 16 data-continuation steps on the same memory.
Cilium modules/theorems 571/4787 -> 571/4787 after each proof commit. BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0. Scoped O1/O2/O4 4/1/1 -> 4/1/1.
Focused Post and Provider builds pass. Ordered closure fails; full lake build and make check have not started.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondDone.lean:88:87: Invalid field `sound`: The environment does not contain `Function.sound`, so it is not possible to project the field `sound` from an expression
Exact next step: migrate Arm64CiliumCallerConfigByteSecondDone.execute to the SecondDataTag.continuation / SecondWriterCall.startContinuation input and SecondWriterCall.resultEnv output. Carry the zero ___a64_load_fault__1 invariant through ReadWrite and Pair (including their existential reached environment) to supply SecondPost.leave's premise. Preserve every theorem name, build and commit each migrated proof, then resume closure, full lake build and make check in order.
Production changes 0; generated B 0; B comparisons 0; checker loads 0; timing runs 0. Proof-only shared-tree work used csub/commit.sh.
Active background PIDs: []. Ordered driver PID 436937 completed. Expected output paths: /workspaces/kprog-raw/formal173/{closure,full,check}.log and .rc. No stage remains running.
Logs and scripts: /workspaces/kprog-raw/formal173. Receipt: kprog/formal/results/m5-m6-formal173-20261206.
