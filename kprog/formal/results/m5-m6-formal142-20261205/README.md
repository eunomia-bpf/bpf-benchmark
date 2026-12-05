# Exported memcpy aligned transfer-loop proof migration

daeedb521dae46ea7207af6bbd63b1e23282b3f5 Migrate exported memcpy transfer loop to aligned advancement; 62	60	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferLoop.lean

0c1a0f404557634e70b17e6b392f7a71898d328a Select exported memcpy copy-tag case from the loop body; 26	24	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferCopyTag.lean

ab05f021c710b68b6116923e961824e4807b1622 Migrate memcpy source stack-pointer proof to exported temporaries; 21	19	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferSourceSP.lean

b1eb4b6477205f239ac34b8f81e98c2823b96752 Migrate exported memcpy copyprefix proof; 4	2	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferCopyPrefix.lean

7f90ca98c3cd53bc22c78380908e70664a0a3b2c Migrate exported memcpy destinationsp proof; 25	23	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferDestinationSP.lean

b2a4ffe3f05c8170cf06e30661769f8746132d34 Migrate exported memcpy copygates proof; 17	15	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferCopyGates.lean

99f4bc90870f458cf7929f4d3817fa3117020fd7 Migrate exported memcpy guardprefix proof; 4	2	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferGuardPrefix.lean

962a71a4b8f8c5163c6845ce61f0ba5601e90a33 Migrate exported memcpy sourceaddress proof; 13	11	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferSourceAddress.lean

cfe979a6f9705d14da2819c5c5bca1319139267c Migrate exported memcpy sourceprefix proof; 3	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferSourcePrefix.lean

78a29e1eff17af10ccb6dc52afcaca32f9ff15dc Migrate memcpy source tag proof to exported memory read; 73	43	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferSourceTag.lean

0bbb1c5b287edee4c1bb2d6b26ca57a6375eea5f Migrate exported memcpy tagstore proof; 14	12	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferTagStore.lean

fa1ce1b5fb29205685b8f0b7d4935bc54fb59a39 Migrate exported memcpy activebody proof; 3	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferActiveBody.lean

8fd032f5c97cf5a017e9d5e4cac28716734f0f77 Prove the exported memcpy aligned iteration and early exit; 63	42	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferIteration.lean

b6f72784bf1fc0d9449bde60b113b1be631592ee Compose the exported memcpy aligned transfer iterations; 26	28	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferSequential.lean

Checks: sourcetag3=0, sourcetag2=1, sequential2=0, sourcesp=0, copytag2=0, iteration4=0, gates=0, sequential=1, iteration=1, inherited-loop=0, iteration2=1, iteration3=1, transfer=1, sourcetag=1.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: Read /workspaces/kprog-raw/formal142/closure.rc and closure.log. The memcpy transfer modules through Sequential build and are committed. The running confirm.sh driver starts full.sh after closure passes; full.sh runs full lake build and then make check after a successful build. If closure or full build fails, fix the first reported module at its first error and commit that checked proof, then continue the unfinished confirmation. If both full.rc and check.rc are zero, record their completed checks. Background driver PID 236093; output /workspaces/kprog-raw/formal142/{closure,full,check}.log; expected finish approximately 2026-12-05T21:35Z. Runtime changes, generated B and checker loads are zero.

Background jobs: {"confirm": {"pid": 236093, "state": "Ss", "output": "/workspaces/kprog-raw/formal142/confirm-launch.log", "expected_finish_utc_estimate": "2026-12-05T21:35:00+00:00", "outputs": ["/workspaces/kprog-raw/formal142/closure.log", "/workspaces/kprog-raw/formal142/full.log", "/workspaces/kprog-raw/formal142/check.log"]}}

Receipt: kprog/formal/results/m5-m6-formal142-20261205/.
