Proof-only migration: linked table writes and LINK exit follow the current caller export.
a19c29c3b146265d0713c6a197aef8726bef06c7 Align remaining helper and ABI continuation proofs with current exports
1fe29276ca0b42fab240c4f4c08a9f18ab295435 Align linked table writes with the current caller export
821c7daed4f4bdc9e054b03c2a532c71e9765723 Align linked LINK exit temporaries with table-write results
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Runtime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.
Inherited continuations147b=0; focused LinkedTableWrites=0; focused LinkedLinkExit=0.
Earlier closure147d=1 at LinkedTableWrites.lean:82:4; closure148=1 at LinkedLinkExit.lean:102:4; both modules corrected and focused builds passed.
Ordered confirmation: {"closure148b": 1, "full148b": null, "check148b": null}.
PID 49741; alive=False; stage=None; expected finish estimate=None.
First current obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerXDPReadRoute.lean:28:2: original memcpy ABI source changed.
Next step: Fix error: KProgFormal/ClightRefinement/Arm64CiliumCallerXDPReadRoute.lean:28:2: original memcpy ABI source changed. Inspect the actual Arm64MemcpyReadSelect.afterSelect statement and update the parts decomposition at line 28; retain the source environment, allocation and distinct table/cell resources. Run the focused Arm64CiliumCallerXDPReadRoute build, commit the corrected module, then run closure, full build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal148-20261205.
