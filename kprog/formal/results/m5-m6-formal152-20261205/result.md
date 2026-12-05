Proof-only migration follows the current caller exports.
b9dccf866059cb0be34d4d7970096e28c012eab8 Align STP GPR20 scalar proof with current conditional export
82f602c31ab73d8658902001d907e55d443d3f94 Align STP GPR20 write-tag proof with current reader temporaries
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4732; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Runtime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused builds: {"scalar": 0, "write-tag": 0}.
Ordered confirmation: {"closure152b": 1, "full152b": null, "check152b": null}.
PID 95691; alive=False; stage=None.
Blocker: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPWriterPrefix20.lean:23:2: actual original memory writer prefix changed
Next step: Migrate WriterPrefix20 extraction at line 23 to the current ABI-kind local read and conditional after the destination-tag loop; derive execution from its actual binding and memory observation, update result and frame proofs, focused-build and commit, then run closure, full lake build and make check in order.
No background jobs remain. Full build and make check have not started.
Receipt: kprog/formal/results/m5-m6-formal152-20261205.
