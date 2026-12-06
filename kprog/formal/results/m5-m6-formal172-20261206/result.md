Proof-only second-byte scalar writer-call composition migration.
1ca77a3ceadff01c8dd120e52cc20ef3d402268f Migrate the second-byte scalar writer call and return composition (production 0).
6618ccbb62439a8eaf900fc716df8c31c2c945c2 Compose second-byte metadata with the current scalar call boundary (production 0).
66993968e8ab01a2c85d89f1e8c341ba63e69c1e Migrate the second-byte read and scalar write composition (production 0).
9bc3964f0ce39f8504d1a327a5492ccc7c17e0f0 Carry the current second-byte scalar boundary through the paired refinement (production 0).
All 14 existing theorem names remain across the four migrated modules; seven call-boundary theorems added. Focused build statuses: {"focused": 1, "closure-second": 1, "readwrite": 1, "focused-retry": 0, "readwrite-retry": 0, "closure-first": 1, "pair": 0, "closure-third": 1, "inspect": 0, "metadata": 0}.
Cilium modules/theorems 570/4780 -> 571/4787. BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0. Scoped O1/O2/O4 4/1/1 -> 4/1/1.
The current width-one path reaches the W10 scalar call in 44 steps and composes with the 59-step writer and two-step return, for 105 total steps. The environment includes the actual second branch temporary and the post-state uses the extracted caller continuation.
Ordered confirmation statuses: {"closure": 1, "full": "not started", "check": "not started"}.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondPost.lean:19:2: original byte post-index/loop exit changed
Exact next step: migrate Arm64CiliumCallerConfigByteSecondPost.parts at line 19 and its source/exit lemmas from the actual Arm64CiliumCallerConfigByteSecondWriterCall.post and tail. The former hard-coded s_trusted_arm64_arm64_sim_xdp_870 post-index subtree and loop exit no longer match the generated source. Derive the current post-index temporary and continuation, retain every theorem name, build and commit that proof, then resume closure, full lake build and make check in order.
Production changes 0; generated B 0; B comparisons 0; checker loads 0; timing runs 0. Proof-only shared-tree work used csub/commit.sh.
Active background PIDs: []. Expected outputs: /workspaces/kprog-raw/formal172/{closure,full,check}.log and .rc. Expected finish: first failing obligation or ordered-stage completion; no duration assumed.
Logs and scripts: /workspaces/kprog-raw/formal172. Receipt: kprog/formal/results/m5-m6-formal172-20261206.
