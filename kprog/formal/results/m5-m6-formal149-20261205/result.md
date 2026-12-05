Proof-only migration: XDP route, context, pointer and MOV/STP prefix follow the current caller exports.
74dc8e6c2cbb8bebebc58b470f20a04fed9a8895 Align XDP reader route proof with the current flag dispatch
ef05458d520287b9e12d1bbc66c67d7973c17881 Align selected XDP context proof temporaries with current export
678faf3aea3b8a77232c4a6ef2d91876808d1b2d Align XDP pointer proof with current context reader export
e18853e0cf5d93e141bb9960f42e32e6fbd6e414 Align MOV STP prefix proof with current caller continuation
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Runtime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused route (focused2), context (context2), pointer (pointer3), MOV/STP prefix (stp3): all exit 0.
Earlier closure149 stopped at XDPContext; closure149b stopped at XDPPointer and MOVSTPPrefix. Those focused builds now pass.
Ordered confirmation: {"closure149c": 1, "full149c": null, "check149c": null}.
PID 64684; alive=False; stage=None; expected finish estimate=None.
Blocker: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPGuards.lean:62:68: Type mismatch
Next step: Fix error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPGuards.lean:62:68: Type mismatch; focused-build and commit that proof, then continue closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal149-20261205.
