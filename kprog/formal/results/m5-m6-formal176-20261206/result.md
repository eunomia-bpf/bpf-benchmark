Proof-only migration of the current second-byte scalar call, zero-write composition, fault completion and pointer-provider composition.
f3b9de94543f59a86da7827c234e0af63b0ee8ee scalar-call; Cilium 571/4787, other applications 0/0.
3103b68c5cfaaf9ec3b016ea0ea3b6e7ae6c786d helper-and-zero-write; Cilium 571/4787, other applications 0/0.
eccc56c10bb94b93d5138c1ec5a9b5555aafa94d loop-exit-and-completion; Cilium 571/4787, other applications 0/0.
439b3f12e2e868423fb9852d14369e9e5a34fb0e current-provider-composition; Cilium 571/4787, other applications 0/0.
All existing theorem names preserved across six modules; production changes 0.
Application module/theorem counts before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 4/1/1 -> 4/1/1 (retained formal175 accounting).
Focused FaultCall and complete SecondAll dependency build passed (exit 0).
Ordered stages: closure exit 1, full not started, check not started.
Ordered driver PID 469268 completed with closure exit 1. No active background jobs remain. Raw logs and stage scripts: /workspaces/kprog-raw/formal176.
First failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpWidth.lean:42:103, source theorem's setWidth assignment equality; rfl does not establish the expected cast of _t'884 into ___a64_l_width__6.
Exact next step: derive ConfigLdpWidth.setWidth from the current linked label20 source, migrate the source equality and its dependent width execution while preserving theorem names, focused-build and commit it, then resume closure, full lake build and make check in order.
Generated B 0; B comparisons 0; checker loads 0; timing runs 0.
Attempt1 focused-dependent log path was reused by attempt2; the first error and error count remain in focused-dependent-attempt1.json. Later attempts retain separate logs.
