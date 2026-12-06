Proof-only second-byte zero-fault invariant and current continuation composition.
1054381c485a3ba939c3a7553ab856a56b119efb foundations proof migration; production 0.
a132f862f8b5c10214db8a6a55d0a8cd906a167e readwrite proof migration; production 0.
b3cae195b87691de072820239fa24124ddf02f36 pair proof migration; production 0.
4284e775235413e592e655926b6b232a4a2e71c1 done proof migration; production 0.
1bff711f9c67f57ee422e0f852fe5d009af271d8 entry proof migration; production 0.
9fe8e1224d85c58eff681195cfd5d53a298ea9c7 datadone proof migration; production 0.
All 119 existing theorem names across the 12 changed proof modules are retained; none added.
Cilium modules/theorems 571/4787 -> 571/4787 after each proof commit; BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0. Scoped O1/O2/O4 4/1/1 -> 4/1/1.
foundations: 0
readwrite: 0
pair: 0
done: 0
closure-first: 1. error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondDataEntry.lean:14:61: Application type mismatch: The argument
entry-first: 1. error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondDataEntry.lean:17:29: unsolved goals
entry: 0
datadone: 0
closure: 1. error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondFull.lean:88:26: Unknown identifier `Arm64CiliumCallerConfigByteSecondExit.writeFault`
Exact next step: Migrate Arm64CiliumCallerConfigByteSecondFull.execute from the retired external-answer/writeFault boundary to the current pointer-provider boundary, compose SecondDataDone with providerCell/providerWord/target and WriterCall.resultEnv, preserve theorem names, then run its focused build and ordered closure/full lake build/make check. First obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondFull.lean:88:26: Unknown identifier `Arm64CiliumCallerConfigByteSecondExit.writeFault`
Active background PIDs: []. Ordered driver completed with closure exit status 1; no stage remains running.
Production changes 0; generated B 0; B comparisons 0; checker loads 0; timing runs 0. Shared proof and receipt commits use csub/commit.sh.
Raw logs and scripts: /workspaces/kprog-raw/formal174. Receipt: kprog/formal/results/m5-m6-formal174-20261206.
