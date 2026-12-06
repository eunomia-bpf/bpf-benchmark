Proof-only migration follows the current caller export.
5317edcbc9b1201edc32abd70a532f85577d3d03 Align second STP scalar materialization proof with current export
a46de2148b602de43c6a8b5c285b03fe3113e907 Align second STP writer tag-reader proof with current export
51893f8b91c9eba5c03a0dc57eae6ae3a5a24f35 Align second STP writer guard proof with current selector
3054af45f555b29e17c11377829f81929ff39890 Align second STP mask-selection proof with current export
195238de98f73345f08714690a1bd3bdcc8c9107 Align second STP writer prefix proof with current export
782765cadc83592ef556850734f86b0f03166798 Align second STP scalar-writer proof with normalized tag prefix
148630e4bb23aac0dc7cd98690ad68e69bc7be28 Align second STP SP-reader proof with current export
d4fdddbf1e50257f9e3399980ab2dcce6047cf21 Align second STP tag-store proof with normalized tag input
6cf9940ab1bd62ebe5be9e74a4b12de77f5df516 Align second STP tag-index continuation proof with current export
e67315850a20185b3483fe989d0278a4a23be54b Align second STP writer-tail proof with current SP read
Proof changes: 283 additions / 242 deletions; production changes: 0. 10 proof commits pushed.
Application inventory (modules/theorems), before -> after: Cilium 568/4735 -> 568/4737; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
Ten focused builds pass: scalar materialization 953 jobs; writer tag reader 954; prefix 955; guard 956; SP reader 957; mask 960; scalar writer 961; tag index 962; tag store 963; tail 964.
Scalar materialization takes 15 steps (66 from readers); the writer prefix/guard/SP composition takes 44. Normalized scalar writer takes 17 steps (51 from mask); tag index takes 7 (24 from scalar).
Ordered stage statuses (0 pass, 1 fail, null no completed status): {"closure156j": 1, "full156": null, "check156": null}.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerMOVSTPWriterSuffix19.lean:37:2: unsolved goals
No background jobs remain; ordered driver PID 165920 exited.
Next step: Migrate Arm64CiliumCallerMOVSTPWriterSuffix19.source_values at line 37: supply the current three guard frame exclusions and four prefix exclusions; update its scalar frame calls to three exclusions, derive the normalized stw_tag__4 observation for the tag-store/tail composition, and update composed step counts. Focused-build and commit that proof, then restart closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal156-20261206. No task worktree created for this proof-only task.
