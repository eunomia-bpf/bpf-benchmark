Proof-only migration of the second pair-load read head, pointer fetch, call/return and first value-tag head.
767406909718fe1f5986aa4a2d64d1082cfacddb second-read decomposition, omitted selection phase, tag and route execution.
e4d518b8240e815b4a05784fa1b4fe935ae4f321 second-read pointer-fetch temporaries.
8122fa18d7fef152f0f661a5bd5a57876b5470aa second-read helper call, guards and return temporaries.
105c4ca398baaaa0abf327ac8f732d76d87b1d79 first value-tag head decomposition and execution.
All 55 existing theorem names preserved across four modules; production changes 0.
Application module/theorem counts before -> after and after each proof commit: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 4/1/1 -> 4/1/1 (retained formal175 accounting).
Focused SecondHead, SecondXdpPointer, SecondXdpCall attempt2 and MrtHead builds passed (exit 0).
Ordered closure attempts 1, 2 and 3 stopped at SecondXdpPointer, SecondXdpCall and MrtHead respectively; all migrated in the commits above.
Latest ordered driver PID 498108 completed with closure exit 1; full build and make check not started. No active background jobs remain.
First failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpMrtSwitch.lean:140:2: actual label20 value-tag switch changed
Exact next step: Migrate the first obligation at KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpMrtSwitch.lean:140:2: actual label20 value-tag switch changed; preserve theorem names, focused-build and commit with csub/commit.sh, then resume closure, full lake build and make check in order.
Generated B 0; B comparisons 0; checker loads 0; timing runs 0.
Raw logs and stage scripts: /workspaces/kprog-raw/formal179. Receipt evidence.tar.gz is a snapshot; live logs stay at that path.
