# Body, return and writer proof migration
18 proof modules pass focused Lean checks and are pushed on master. Production changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.
Application-named proof inventory (modules/declarations): Cilium 568/4727 -> 568/4721; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Program acceptance counts were not measured in this proof-only step.
O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1. All six source hashes match; new complete obligations 0/0/0. M5 remains open pending package closure and the complete obligation-scope audit.
M6: 662/662 retired paths absent; 1240/1240 frozen hashes match; 140 canonical C headers retained. Additional removals 0; existing cleanup-log.md:393 retirement entries apply.
The current exported conditional before RETURN materialization adds one internal transition. Writer prefix18 + ABI/selector14 + SP preparation13 + address18 =63 internal transitions after the store-tag26 prefix. The obsolete mwr_arm local was removed from the proof state; selector209 is derived from the actual constant tests. Runtime sources and imported semantic boundaries are unchanged.
The original 35-target closure and expanded 48-target final closure both exited 1. The final detached driver PID851799 finished; no task jobs remain running. Full lake build and make check have not started.
Exact next step: start with Arm64CiliumCallerMOVReturnEntry.lean:56 and its current MOVReturnProvider step count, then Arm64CiliumCallerMOVMemoryWriterMask.lean using this task's checked MemoryWriterMask migration. Continue MemoryWriterUnmaterialize, FmovDestinationSite and ModifiedRead from the first error locations below, focused-checking each module and its direct dependents. Rerun closure-final.sh after the dependency migration; on exit0 it starts full.sh automatically. The full package checks remain the completion boundary.
Final failed modules and first error locations:
Arm64CiliumCallerMOVReturnEntry.lean:56: Type mismatch
Arm64CiliumCallerMOVMemoryWriterMask.lean:65: Type mismatch
Arm64CiliumCallerMemoryWriterUnmaterialize.lean:77: Type mismatch
Arm64ModifiedRead.lean:185: Tactic `apply` failed: could not unify the conclusion of `@InternalRun.step`
Arm64FmovDestinationSite.lean:79: Type mismatch
Start from results/m5-m6-writer-caller-20261205/{checks.json,commits.json,dependents.json,background.json,obligation-recount.json,m6-audit.json,self-review.json} and the raw closure-final.log. The build scripts are retained in the receipt.
Unrelated dirty results/m5-cilium-caller-export/packaging.json is preserved. Pending proof paths: none.
Proof commits:
5ce615f72e9795ca9a94ba7797df88d55d9b6e39 Align R30 tag proof with exported temporary names
cd46c4d7a27586ebe3040e0e6f0422952732f8df Align return provider proof with exported conditional and temporaries
a6dee5fe579eb6e12d62fef93582b08431b025c2 Align Arm64CiliumCallerMOVReturnProvider with current exported execution
20dd1bfddda1a197717e43099e2d0a8d664afcf4 Align Arm64CiliumCallerReturnMaterialize with current exported execution
eaeb8ca3ed79c83f879bb4ff5949bc456a436486 Align store tag proof with exported temporary names
324931107f2a3271208b7f22461f638283db2a4c Align memory writer prefix proof with exported tag and ABI layout
69ff86ba99d5b5dcfd9201c62ce5b620cba8a245 Align memory writer guard proof with exported selector steps
71bdb5a66d219a531c4a7834c9ab0768129aac46 Align memory writer SP proof with exported source and frame selectors
92f79be01f4e06008370a5ec88683a7d0fa7a1c7 Align memory writer address proof with current exported frames
1acb03d1a6b2b9e7f72f18ebd55d84470a22a0bd Align Arm64CiliumCallerMOVR30Word with current exported execution
44ec25b274e7eabf03cfb0a5334eb4fe0d989015 Align Arm64CiliumCallerMOVR30Tag with current exported execution
a63989e598dd256c06491485fdd08977020b18ef Align Arm64CiliumCallerMOVReturnCache with current exported execution
409b53c639ee30b20ec4cccd1fea401ced229b89 Align Arm64CiliumCallerMOVMemoryWriterPrefix with current exported execution
24b7ed09390d5019d61f041f0e5a04f257ac8453 Align MOV memory writer guard with exported selector steps
dd34b644e5c2bfe464fd551a03cd323ac2471737 Align Arm64CiliumCallerMOVMemoryWriterSP with current exported execution
159b232b4dac35697ff889e366fc7c063b45f7fa Align Arm64CiliumCallerMOVMemoryWriterAddress with current exported execution
87cb8847a5e277017540c0060120150d079ce45d Align memory writer mask proof with exported fragments and prefix count
e9b7d8db732ae931f76e54d45421dabf87252b3b Align MOV reader continuations with exported result temporaries
