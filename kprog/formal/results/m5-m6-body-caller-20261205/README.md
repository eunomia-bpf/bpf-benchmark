# Body and caller proof migration
26 proof modules pass focused or dependency Lean checks and are pushed on master. Proof delta +62/-62. Production changes 0; new declarations 0; added admissions 0. Generated B 0; checker loads 0; timing runs 0.
Application-named proof inventory before -> after: Cilium 568/4727 -> 568/4727; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Application acceptance counts were not measured in this proof-only step.
O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1. Six witness source hashes match. New complete obligations 0/0/0. M5 remains open pending package checks and complete obligation-scope audit.
M6: 662/662 retired paths absent; 1240/1240 frozen hashes match; 140 canonical C headers retained; additional removals 0. Existing cleanup-log.md:393 retirement entries apply.
The six initially named modules pass. Dependency checks migrated the ADD call compositions, MOV ABI/context, SP alignment/preindex/writer, memory-offset fragment identifiers and R30 word temporaries. Semantic premises and imported boundaries remain.
The dependency closure and final focused package check exit 1. No task jobs remain running. Full lake build and make check have not started.
Exact next step: read final-focus.rc and the first error contexts in final-focus.log. Start with KProgFormal/ClightRefinement/Arm64CiliumCallerR30Tag.lean, which retains stale exported references. Preserve and finish the pending change in kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerMemoryWriterAddress.lean; its diff is results/m5-m6-body-caller-20261205/pending.patch. The MOV prefix passes and is committed. MemoryWriterAddress retains one unverified temporary-reference draft; finish it after migrating R30Tag.
Then run /workspaces/kprog-raw/formal120/closure.sh (the nine original direct dependents plus all expanded proof targets). Fix its remaining dependency errors, focused-check and commit each passing module. Once that closure passes, start detached lake build then make check with the formal119/next.sh settings (CPUs 16-19, LEAN_NUM_THREADS=2), writing logs and completion files under a new task raw directory.
Start from results/m5-m6-body-caller-20261205/{checks.json,commits.json,dependents.json,background.json,obligation-recount.json,m6-audit.json,attempts.json,pending.patch} and /workspaces/kprog-raw/formal120/final-focus.log.
The unrelated dirty results/m5-cilium-caller-export/packaging.json remains preserved.
Proof commits:
a00321516075988c0f2dfab98596794f52062310 Align Arm64MulPrefix with current exported execution
5f478689f38131b422976c377711ffa097fa8e17 Align Arm64CompareOperands with current exported execution
864c089adb93768b62529d1874722bf5283daed1 Align Arm64CiliumCallerMOVABIBase with current exported execution
611eb09a05656a3cb3e7f0a030e91694669434e3 Align Arm64AddRegisterBody with current exported execution
97c04a2a1c021f8be055165daa544d22f1296a7c Align Arm64AddImmediateBody with current exported execution
100e6a421f09e88babf1a5f012c21e01ca263b39 Align Arm64CiliumCallerHeaderSource with current exported execution
e4c44a570e6c26b1b32f828d21e1fa0bab2ec466 Align Arm64MulBody composition with current operand prefix
0d33837fc866f8dcb6041836b1c178a433dbb422 Align Arm64AddImmediateCall with current checked dependencies
b4f1e8f2a8e664c7ed04434e9feb28c012d49b5e Align Arm64AddImmediateCallRights with current checked dependencies
3303b22f033c079cdae51bece8adad0d13622c36 Align Arm64CiliumCallerMOVContextGPR with current checked dependencies
a0cc4908156886a316de5b413a6bf96074f445a0 Align Arm64CiliumCallerSPAlignment with current checked dependencies
b146778c189ac255ed791569159ee99ae9112ad3 Align Arm64AddImmediateNativeCall with current checked dependencies
f9dc1c2dcdfa60e582d41adbea5fe8b60425732a Align Arm64CiliumCallerSPPreindex with current checked dependencies
7ff1af7a0f1a52063e6f0153bd3d916ec8048609 Align Arm64AddImmediateNativeCallRights with current checked dependencies
e8a5312d6f1fe0f60b4ae3cfc27573acd404d72c Align Arm64AddRegisterCall with current checked dependencies
169a92cb570539997207265fc63084061ae7d7a2 Align Arm64AddRegisterNativeCall with current checked dependencies
c249b28fcec12a3449e5fa140d7cebbafa8a6986 Align Arm64AddRegisterNativeCallRights with current checked dependencies
ccf7e6939360660b4bc0a4e5b7fe53aeb1a29e35 Align Arm64CiliumCallerLinkedSPCall with current checked dependencies
6f5bfd4389d6628301714656daba2d27ce4e8bd7 Align Arm64CiliumCallerMemOffset with current checked dependencies
2917f89027a2f0587e011b2e003cc97363a01501 Align Arm64CiliumCallerSPAlignmentEntry with current checked dependencies
75b97cb90d86b6b81d53909d7038294cbf7ed388 Align Arm64CiliumCallerSPWriterCall with current checked dependencies
7185f1b88c7e7011472a6b2164bacc065e268840 Align Arm64CiliumCallerSPWriterEntry with current checked dependencies
9cdab8bc8e7cc35a9b1de6086f3d02da18b4c9b3 Align Arm64ProgramEntryAddCall with current checked dependencies
b0609cee1ddd58da507062f2aaff589a26a59776 Align Arm64ProgramEntryAddCallRights with current checked dependencies
3031d1f98334a4dbc8ba2148611c76a883e9016d Align Arm64CiliumCallerR30Word with current exported temporaries
42405ce969c1e519b942b33c281fd507ccdc7024 Align Arm64CiliumCallerMOVPrefix with current exported temporaries
