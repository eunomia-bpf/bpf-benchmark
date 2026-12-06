Proof-only migration of configuration-byte width and tag-read temporaries to the current caller export.
b5f37c0e4866322184760c01dbbfdf90b7dd1385 Align configuration-byte proof with current caller export
Proof changes: 16 additions / 16 deletions; production changes: 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4737 -> 568/4737; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused configuration-byte build exit status: 0.
Ordered stage statuses (0 pass, 1 fail, null no completed status): {"closure160": 1, "full160": null, "check160": null}.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteCopy.lean:17:2: actual original width1 byte copy changed.
No background jobs remain.
Next step: Migrate Arm64CiliumCallerConfigByteCopy.parts: current byte-copy loop is nested in s_trusted_arm64_arm64_sim_xdp_698, whereas the proof extracts a conditional from _671. Preserve the builtin arguments (load_value__38, lb_addr__8, memory_off__2). Focused-build and commit ByteCopy, then migrate ByteFault (closure160 also reports lines 15, 147 and 169) and restart closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal160-20261206. Shared-tree proof-only task; no task worktree created.
