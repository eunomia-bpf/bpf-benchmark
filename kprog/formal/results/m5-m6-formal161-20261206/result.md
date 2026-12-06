Proof-only migration of the current nested byte-copy loop, read temporary and branch composition.
51ceff3ea59a5f87b0e79c79d2f8074f7c5e85e4 Align byte-copy extraction with current caller loop
d64f89e4004a1f9a5a75c2f7997266e89aa772cf Align copied-byte read proof with current temporary
17a92940a0ddef2d8327ac768269afae492d51a9 Align byte-copy branch proof with extracted selection
Proof changes: 26 additions / 15 deletions; production changes: 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4737 -> 568/4737; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
Focused Copy, CopyRead, CopyPath builds: exit status 0. Source-shape diagnostic: exit status 0.
Ordered stage statuses (0 pass, 1 fail, null no completed status): {"closure161c": 1, "full161c": null, "check161c": null}.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteFault.lean:15:2: actual byte-load kind6 fault call changed.
No background jobs remain.
Next step: Migrate ByteFault at lines 15, 147 and 169 to the current tag6 register-pointer branch. Its checks now selects Ssequence (Sloop _626 _627) (Sset fault_result__1 (pointer == null)); the existing execute conclusion targets inputFunction [6]. Prove the actual pointer-resolution and fault-flag steps on the same memory, propagate that source boundary through its dependent proofs, and update stale resultEnv/initial_fault temporaries. Then run closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal161-20261206. Shared-tree proof-only task; no task worktree created.
