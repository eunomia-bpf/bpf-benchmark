Proof-only migration follows the current caller export.
a0e11713d1b47b921afc38b91a83acef3136a3ad Align STP writer guard proof with the reached ABI conditional
22dedc192d2ccdbe2cefa7bbbfd0ae2b13e29e7f Align STP mask proof with current selection temporaries
27b615639cbe83740b8bbbf058159097e52372ac Follow scalar tag normalization in the STP writer proof
e524950424462e6a0e0b8bcaf3e8dc3fa94fe3f4 Align STP SP setup proof with the current branch layout
3383312fa3663405a9f68514b1bcb1095dd4c1f5 Compose the migrated first STP writer suffix proof
55ec441ece720dda745588d4c3e79ffcd98528c2 Align STP tag-word proof with the normalized tag source
e14a2b8ed9f09e23220f8f4a3a4255fe97be5405 Align STP tag-index composition with scalar normalization
4b476053df95aeb7931778ae69285c8ee2a973ce Align STP writer tail proof with current SP read and tag input
Proof changes: 221 additions / 187 deletions; runtime changes: 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4735; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
The predecessor count 4732 -> 4731 (a0f2d3e6e1) replaces arm_source with abi_source and four obsolete evaluation lemmas (constant_eq, zero_value, one_value, arm_value) with three ABI lemmas (abi_value, abi_eq, tag_false). See predecessor-count-change.json.
This task changes 4731 -> 4735: the guard replaces four ABI/arm lemmas with three register/flag lemmas (-1); scalar normalization adds five evaluation/frame lemmas (+5).
Focused builds pass: guard 939 jobs; SP 940; mask 943; scalar 944; tag-index 945; tag-word 946; tail 947; suffix 948. Earlier attempts and errors remain recorded.
The guard selects the actual SP branch in 7 steps; the ABI-reading prefix composes in 31 steps, SP setup in 44, and the first writer through scalar setup in 113. The normalized tag, complete heap and temporary frames follow the actual source.
Ordered confirmation: closure154 through closure154h each exit 1 at the successive recorded first obligation; full154 and check154 not started.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPSecondOffset.lean:21:2: actual caller memory-offset prefix changed
Next step: Migrate Arm64CiliumCallerMOVSTPSecondOffset extraction from the actual current second-offset subtree, replacing obsolete s_trusted_arm64_arm64_sim_xdp_580; migrate execution, result and frame proofs; focused-build and commit; restart closure, full lake build and make check in order.
No background jobs remain. Confirmation PID 128764 and all prior stages exited. No worktree was created for this proof-only task.
Receipt: kprog/formal/results/m5-m6-formal154-20261205.
