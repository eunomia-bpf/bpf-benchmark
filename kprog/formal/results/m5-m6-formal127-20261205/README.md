# Exported memset proof closure migration

11 proof commits pushed. Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Per-application proof inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Program acceptance counts unchanged.

O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; newly completed obligations 0/0/0. M5 remains open.

M6: 662/662 retired paths absent; 1240/1240 frozen files byte-identical; 140 canonical C headers retained. Additional removals 0; cleanup-log.md:393 prior retirement entries apply.

Commits:

7cba36a2869655b0564d6475e2f4b436e8640177 Migrate the stack action proof to the exported memset handler; proof 16	6	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetStackAction.lean

73241628c8224b6854ced71b6c62fb96100fa6d3 Migrate the memset pointer route to the exported readback statement; proof 37	40	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetPointerRoute.lean

fb6ec084a06c1c9c7a9cf71eb98ed1fdb69ea1d6 Propagate the current ABI environment through memset loss setup; proof 10	6	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetLossSetup.lean

77167ff969463362a9776bf01b64c7a42dc6aa44 Connect memset store preparation to the exported stack action; proof 7	7	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetStoreRoute.lean

12ac38aa54b6782859a3aa6bccfc2e9b13ea6141 Migrate the post-store loop proof to the exported memset statements; proof 23	15	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetStoreBackedge.lean

21d2b52380e59126d1c801356e4ab5a0972cc325 Follow the exported SP temporaries in the stack-base backedge proof; proof 6	6	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetStackBaseBackedge.lean

aede4121f30f7914dcd8ee8e860696dd784d9c0d Compose the current exported memset byte-iteration entry; proof 7	8	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetIterationEntry.lean

69ca17cea949d5e878780b0102a5e3103169ac3d Propagate the exported memset input count to the write-loop entry; proof 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetWriteLoop.lean

007059322a63972ffa96c74ddfff9fcf4e4f13e9 Follow current helper returns in the memset tag-transfer proof; proof 21	21	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetTagTransfer.lean

1e4ab72a2d982aaf318c02d31442587f5c09f645 Follow the exported memset tag-transfer selector temporary; proof 8	8	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetTagTransferLoop.lean

9cd45f5b1be0bf1a1fb98084764cb49fd72ab776 Migrate the memset tag-transfer store temporaries; proof 30	30	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetTagTransferStore.lean

Checked transitions: StackAction 14; PointerRoute original 341; LossSetup original 352; StoreRoute 37; StoreBackedge 17; StackBaseBackedge 12; IterationEntry 184; WriteLoop original_entry 168.

Latest closure: closure6, exit None; exact logs at /workspaces/kprog-raw/formal127.

Next: inspect closure6.rc and closure6.log. If closure passes, start full.sh detached and record its PID; otherwise migrate the first reported source-proof failure and check its direct dependents.

Background jobs: {"closure6": {"pid": 978643, "logs": ["/workspaces/kprog-raw/formal127/closure6.log"], "expected_finish_utc_estimate": "2026-12-05T15:21:52.645319+00:00"}}

Full build/check status: {}

Receipt files: kprog/formal/results/m5-m6-formal127-20261205/.
