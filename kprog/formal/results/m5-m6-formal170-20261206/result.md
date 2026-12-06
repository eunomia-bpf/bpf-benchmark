Proof-only second-byte exit and dependent boundary migration.
6c78b13e1e7b9e42fbd49efe52ed41a3f556e816 Align the second-byte exit proof with guarded load initialization (proof 85 insertions/94 deletions; production 0).
b49bd549d560555dd5e8fd8886e10903dc8ba16c Migrate the second-byte data selector proof through context guards (proof 175 insertions/48 deletions; production 0).
e5e1c49200c8aa0c0d18348af9630767c7ea9a0e Migrate the second-byte reader dispatch proof to nested tag tests (proof 48 insertions/80 deletions; production 0).
5b1d2da701b0b213b4e0216b45ca99a215d7ae9a Align the second-byte pointer and width boundary with the current loop (proof 28 insertions/22 deletions; production 0).
3b025e971533dc193a288f4cbd5434e83367b993 Extract the second-byte copy proof from the current width choice (proof 2 insertions/2 deletions; production 0).
ae250827a4ba804b107c99a2d0bad61e3d8bfaa5 Use the reached temporary in the second-byte copy-read proof (proof 8 insertions/8 deletions; production 0).
02f02888623a721c072894042005e19ace489f05 Share the reached width choice with the second-byte copy path proof (proof 2 insertions/11 deletions; production 0).
214eee451e71f9b5f1e361bcf79fc2662d07c4cd Migrate the second-byte result continuation and environment frames (proof 21 insertions/21 deletions; production 0).
All 88 prior theorem names remain; 9 supporting lemmas added. Every committed boundary passed its focused build.
Cilium modules/theorems 570/4771 -> 570/4773 -> 570/4780; subsequent proof commits retain 570/4780. BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0. Scoped O1/O2/O4 4/1/1 -> 4/1/1.
The exit copies the resolved pointer flag, initializes the load temporaries and reaches the guarded data body in 16 steps. The tag walk and context guards compose in 63 steps; the nested reader dispatch takes 32, pointer/copy setup 33, and post-copy result continuation 10. The real one-byte storebytes witness and undefined-cast behavior remain.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondResultTag.lean:32:53: actual second metadata tag/source loop changed
Exact next step: migrate Arm64CiliumCallerConfigByteSecondResultTag, starting at bodyCache/chooseBody line 32. Extract the actual metadata tag dispatch from SecondTagPrefix.tail, replace the former md_tag/mrt_src selector environment with the current mrt_value_tag path, and update its current temporaries, source_run and finish composition while retaining every theorem name. Arm64CiliumCallerConfigByteResultTag provides the current first-byte pattern. Run the focused build and commit, then resume closure, full lake build and make check in order.
Closure170 through closure170h retain each first error with its source commit. Full lake build and make check were not started because closure170h exited 1.
Production changes 0; generated B 0; B comparisons 0; checker loads 0; timing runs 0; new admissions 0. No task worktree was needed for proof-only shared-tree changes.
Active background jobs: []. Expected outputs: /workspaces/kprog-raw/formal170/closure170h.log and .rc, then full.log and .rc, then check.log and .rc. Expected finish: first failing obligation or ordered-stage completion; no duration assumed.
Logs and scripts: /workspaces/kprog-raw/formal170. Receipt: kprog/formal/results/m5-m6-formal170-20261206.
