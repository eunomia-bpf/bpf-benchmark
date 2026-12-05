# Exported selector and downstream proof migration
Five named failing modules pass focused Lean checks and are pushed. Sixteen proof commits also restore ten exact original arithmetic statements and migrate their checked direct continuations. Production changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.
Application proof inventory (modules/theorems): Cilium 568/4721 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Program acceptance counts were not measured in this proof-only step.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; six source hashes match; new complete obligations 0/0/0. M5 remains open.
M6: 662/662 retired paths absent; 1240/1240 frozen hashes match; 140 canonical headers retained. Additional removals 0. Existing cleanup-log.md:393 retirement entries apply.
The predecessor's decrease of six was a net inventory change: twelve removed theorems and six new selector theorems. declaration-audit.json names all twelve removals and their commits. Ten original arithmetic statements are restored and kernel-checked. The two MemoryWriterPrefix/MOVMemoryWriterPrefix arm_source identities remain removed, with no same-statement replacement: their armBody/parts.otherArm source extraction was deleted when the current export eliminated that assignment. These two statements remain an explicit incomplete migration item; no substitute source identity is counted as the original statement.
The 67-target closure exited 1. All task jobs finished; no background jobs remain. Full lake build and make check were not started.
Exact next step: migrate the following first failing modules from the retained closure3.log, check their direct dependents, and rerun closure3.sh. Its exit0 path automatically starts full.sh (lake build followed by make check). Resolve the two original source identities from declaration-audit.json without claiming changed statements are equivalent.
error: KProgFormal/ClightRefinement/Arm64CiliumCallerPostindex.lean:39:83: Type mismatch
error: KProgFormal/ClightRefinement/Arm64FmovNumeric.lean:49:109: Type mismatch
error: KProgFormal/ClightRefinement/Arm64CompareRhs.lean:92:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64ModifiedLslOneCall.lean:115:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64ModifiedNoneCall.lean:101:2: Type mismatch
Start from kprog/formal/results/m5-m6-selector-closure-20261205/{checks.json,dependents.json,declaration-audit.json,obligation-recount.json,m6-audit.json,closure3.sh,full.sh}. Raw logs: /workspaces/kprog-raw/formal122/.
Unrelated dirty state, including results/m5-cilium-caller-export/packaging.json, is preserved. Pending proof paths: none.
Proof commits:
7ffb65861ee03ebc5ba1e2141cb44a3feefca2b0 Restore ten original writer arithmetic statements
b153c73d9d08abd181f8f4a04139ebf00f302f33 Align MOV return entry with current exported transition count
012931992f9ae1ccde9a0d288a81b41579ac2f3c Align MOV writer mask with current exported temporaries
b26c2501afcf8d01965a57d311d9ee972776ad7c Align FMOV destination proof with exported call temporary
a52e24035dad57e4864fd5df1a3062c3f19fefcf Align writer unmaterialization with exported temporaries and prefix count
8f9137d904c9516dc278dacf79470637d8258f2c Align MOV writer unmaterialization with exported temporaries and prefix count
c4e185087c130a5bac6bfbbbeaba5d71c9f57631 Preserve scalar modified-read proof through exported register selector
9b26192ec44d446afba9507af3495782f8052e95 Align Arm64FmovReadEntry with current exported execution
874199b9a2f94efb39dafb36181d08df06f9f4a9 Align Arm64ModifiedPrefix with current exported execution
eed52e6310a9625760e693537faad6e207b8912a Align Arm64CiliumCallerMOVStoreTag with current exported execution
3c959c55acff89d0ad1e5c2459b3a3c10028fcb3 Align Arm64CiliumCallerMemoryWriterTag with current exported execution
e96801e402e37450bf9555b9a9a7567297abde17 Align Arm64CiliumCallerMOVMemoryWriterTag with current exported execution
0656c20b4e7ad2ed4c17377f67cb5633a8b3663d Align Arm64CiliumCallerMemoryWriterTail with current exported execution
06f3a6a2d8ad09a7d1712732ddc842f255ea3ea2 Align Arm64CiliumCallerMOVMemoryWriterTail with current exported execution
9f4cfd06f5cdab816a2f542ef1dbccb91dc7ba3a Align Arm64FmovReadOperands with current exported execution
5a596aad976ba2952dff96c896a768d1ec5e54ee Align Arm64ModifiedCall with current exported execution
