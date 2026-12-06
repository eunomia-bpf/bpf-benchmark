Proof-only migration of Arm64CiliumCallerConfigByteSecondFull.execute to the current same-heap pointer-provider boundary.
Proof commit aa7e38a6ff2e6db1a8fdd37279309f4e374a4fd1: compose Provider.execute with DataDone.execute and WriterCall.resultEnv; production 0, proof +24/-41.
The existing execute theorem name is retained; no theorem names added or removed.
Formal module/theorem counts: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon and Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 4/1/1 -> 4/1/1, retained from the preceding proof receipt.
Focused Full build passed (exit 0); closure exited 1; full lake build and make check were not started.
First failing obligation: error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondFaultCall.lean:17:17: Unknown identifier `Arm64CiliumCallerConfigByteSecondExit.writeFault`
Exact next step: migrate Arm64CiliumCallerConfigByteSecondFaultCall.source/continuation/execute/leave from the removed writeFault/faultContinuation boundary to the current source continuation, preserving theorem names and deriving the source shape from the linked program; then migrate its dependent fault completion and SecondAll composition as required. Run a focused build and commit each successful proof migration, then rerun ordered closure, full lake build and make check.
No active background jobs remain. Ordered driver PID 457912 completed with closure exit 1.
Production changes 0; generated B 0; B comparisons 0; checker loads 0; timing runs 0.
Raw logs and stage scripts: /workspaces/kprog-raw/formal175. Receipt: kprog/formal/results/m5-m6-formal175-20261206.
