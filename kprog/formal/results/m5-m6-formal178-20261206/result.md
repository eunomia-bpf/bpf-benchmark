Proof-only migration of the linked pair-load read head and dependent pointer/call execution.
35766ec9a4864d434034f515d51e73c936d75d51 read-head decomposition, removed selection phase, tag and route proofs.
d2a526bda85c140b76a0780d2f78b408194136f6 XDP pointer-fetch temporaries.
184c7be4a6380a10e2f8877c0165d4774f48d6f7 XDP call, guards and return temporaries.
All 46 existing theorem names preserved across three modules; production changes 0.
Application module/theorem counts before -> after and after each proof commit: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 4/1/1 -> 4/1/1 (retained formal175 accounting).
Focused ReadHead attempt2, XdpPointer and XdpCall builds passed (exit 0).
Ordered closure attempts 1 and 2 stopped at XdpPointer and XdpCall respectively; both migrated in the commits above.
Latest ordered driver PID 486582 completed with closure exit 1; full build and make check not started. No active background jobs remain.
First failing obligation: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpSecondHead.lean:29:2: actual label20 second read changed
Exact next step: Migrate the first obligation at KProgFormal/ClightRefinement/Arm64CiliumCallerConfigLdpSecondHead.lean:29:2: actual label20 second read changed; focused-build and commit with csub/commit.sh, then resume closure, full lake build and make check in order.
Generated B 0; B comparisons 0; checker loads 0; timing runs 0.
Raw logs and stage scripts: /workspaces/kprog-raw/formal178. Receipt evidence.tar.gz is a snapshot; live logs stay at that path.
