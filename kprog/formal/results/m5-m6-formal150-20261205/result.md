Proof-only migration follows the current caller exports.
7771b4cafd48e56f541a0d801bed49595d90c2bb Align MOV STP alignment proof with current export
31c28d01676e87bea489b1215a8d8cc0ba891de4 Align XDP field proof with current reader export
0fa843b448ca5007d4d3af560ffa3b2f4ebc15ce Align MOV STP guards proof temporaries with current export
7517a0ef7dd86f289c3d530b98a89bbb188d6bf3 Align MOV STP numeric offset proof with current export
ffc97a3710564a8c581145d7d8c77c16c3d684d1 Align MOV STP memory offset proof with current caller fragments
a7e953c67809e4b047b6d6d51da771e82f4d6a26 Align STP GPR20 word proof with current reader temporaries
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Runtime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused builds: {"alignment": 0, "field2": 0, "guards": 0, "numeric": 0, "offset": 0, "word": 0}.
Ordered confirmation: {"closure150e": 1, "full150e": null, "check150e": null}.
PID 79378; alive=False; stage=None.
Blocker: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPTag20.lean:62:85: (deterministic) timeout at `whnf`, maximum number of heartbeats (200000) has been reached
Next step: Fix error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPTag20.lean:62:85: (deterministic) timeout at `whnf`, maximum number of heartbeats (200000) has been reached; focused-build and commit that proof, then continue closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal150-20261205.
