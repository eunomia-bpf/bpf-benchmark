# formal87 result

667c26512dc280f4cf3183d00c485b5653d2f2ca Migrate Arm64ProgramEntryOrnCall proof environment to current exported source
b366eba39e52f9b293d22e1efff9e9f763f422b2 Migrate Arm64SelectPathCall proof environment to current exported source
f20a15ec87519e2f5c70270800ee881f996151f6 Migrate Arm64CompareBody proof environment to current exported source
732a2017fb3050cac315bc6c5b9b1a9a2f78b2f3 Migrate Arm64CiliumCallerABIBase proof environment to current exported source
c83065cff6f17421cbc03671c8308c16a157a34e Bind CNEG condition pointer temporaries to current exported source
71dec6ff858f0caa8177558160f626263b6c04bf Migrate Arm64ProgramEntryFmovCall proof environment to current exported source
454e8106a37c09c2869eeeddb7422e69a94c2d0d Migrate Arm64OrnReadEntry proof environment to current exported source
fd04da504a93ea6044be749eeec583e16f86be35 Migrate Arm64CnegNumeric proof environment to current exported source
a4f3d0ffa24f23369657b67de0101f062d64cb54 Migrate Arm64SelectBranch proof environment to current exported source
9164cda582d2b2e1033f705b0fccb788addf6881 Migrate X86ProducerPushExitSource proof environment to current exported source
0265af48d0017326877791a71417127aa4809407 Migrate Arm64CiliumCallerMOVABIBase proof environment to current exported source
7667095c009fb3e3482c250f9dcef964a31d1d12 Migrate Arm64CiliumCallerHeaderSource proof environment to current exported source
9f630543736b913d4a12873f6c0a4318c27cdee8 Prove actual PUSH tail register tag helper execution
2f2701bac2baa73155127780b124ec5ae27a4afe Prove scalar PUSH tail tag copying and normalization

Twelve changed modules pass focused Lean checks. Production delta 0; changed-module theorem declarations 132 -> 136; no added admissions.
Application proof inventory before -> after: Cilium 568/4717 -> 568/4717; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. No program generation, loads or timing runs.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; all six witness source hashes match; additional complete obligations 0/0/0.
M6: 662 retired paths remain absent; 1240 frozen hashes match; 140 generated C headers retained; additional removals 0.

Initial full checks: lake-full exit 1, make-full exit 2. Later checks: lake-second: exit 1, 292.28 s; make-second: running or queued.
Latest downstream failures: Arm64ProgramEntryCntCall:16; Arm64FmovDestinationSite:21; Arm64OrnRhsCall:14; Arm64CnegPath:9; X86ProducerPushExit:57; Arm64SelectEqWrite:8; Arm64CiliumCallerMOVContextGPR:182; Arm64CiliumCallerWidthPrefix:25. Full M5/M6 closure remains open.

Next: Continue X86ProducerPushExitSource.tailAfterTag after tail_tag_execute and tail_tag_scalar: prove the original RSP pointer reload, width_effective call, pointer selection, shared-word and pointer stores; thread the resulting temps and memory through X86ProducerPushExit.from_cache. Its old unchanged-heap conclusion omits those effects.
Then repair the downstream modules named above and continue lake build and make check. Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean and X86ProducerPushExit.lean; logs and scripts are under /workspaces/kprog-raw/formal87.
Background launcher PID 4073909; child PIDs and expected finish UTC are in background-jobs.json. Read the completed lake-second/make-second logs before launching another full check.
Unrelated dirty packaging.json and other writers preserved.
