Proof-only second-byte width and tag-reader migration.
2e17b46c88ecd4e049afecde0fb2b712a66f302f Align the second-byte width proof with the exported return temporary (proof +5/-5; production 0).
2a97d5dbf18255841290f0071bd8e5ac6310d693 Align the second-byte tag reader proof with the current export (proof +14/-14; production 0).
Both focused builds passed. The actual second-width return temporary is _t'783. The tag walk uses ___a64_l_reg__106, _t'14123, _t'14124 and _t'784 and retains its 31-step read and 42-step width/read composition.
All 21 prior theorem names retained: width 6/6; tag reader 15/15; no theorem added. Cilium modules/theorems 570/4763 -> 570/4763 after each proof commit; BCC, Katran, OTel, Tetragon and Tracee 0/0 -> 0/0 each. Scoped O1/O2/O4 4/1/1 -> 4/1/1.
Closure168 first reached SecondTag.tag_read; after the tag migration, closure168b stopped at SecondFault. Full lake build and make check were not started, preserving the required stage order.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondFault.lean:15:2: actual byte-load kind6 fault call changed
Boundary extraction passed: SecondTag.checks is an Sifthenelse testing ___a64_fault_tag__2 == 6, with an Ssequence true branch. SecondFault.parts still expects an Ssequence root and the old kind6 input-call shape.
Exact next step: extract the current tag6 branch in Arm64CiliumCallerConfigByteSecondFault.lean, migrate its statement extraction and execution/environment proofs and their dependents while preserving every theorem name; build and commit the focused boundary, then closure, full lake build and make check in that order. Arm64CiliumCallerConfigByteFault provides the current first-byte tag6 branch proof pattern.
Production changes 0; generated B 0; B comparisons 0; checker loads 0; timing runs 0; new admissions 0. This session changed proof sources only.
All jobs exited. Background PIDs: none. Expected finish: no active stage. Outputs: /workspaces/kprog-raw/formal168; committed receipt: kprog/formal/results/m5-m6-formal168-20261206. No task worktree created.
