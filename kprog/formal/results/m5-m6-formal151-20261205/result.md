Proof-only migration follows the current caller exports.
62d498d16f0c830fd7bfbe5f7904dc5917643b49 Align STP GPR20 tag proof with current reader temporaries
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Runtime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused builds: {"tag": 0}.
Ordered confirmation: {"closure151": 1, "full151": null, "check151": null}.
PID 83978; alive=False; stage=None.
Blocker: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPScalar20.lean:17:2: actual STP scalar materialization changed
Next step: Migrate Arm64CiliumCallerMOVSTPScalar20.lean:17 to extract the current outer Sifthenelse and its scalar branch before the materialization loop. Update source and execution proofs from that export, focused-build and commit, then run closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal151-20261205.
No background jobs remain. Full build and make check have not started.
