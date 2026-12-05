# Exported memcpy flag, tag, byte and post-store proof migration

3d2b28e37271e073c58d0ce39ee59d0ae1becdfb Align memcpy flag preservation with exported transfer and entry steps; 3	3	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyFlagMemory.lean

55fbfaaf108ce59e712b0ba2d033cdef9f73869d Align memcpy tag loop composition with exported source; 8	6	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTagLoop.lean

5e3ccd0e61698abdbd60f6aa0f091e3e8c3db774 Align memcpy byte guards with exported temporary and cast; 5	5	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyByteGates.lean

a0456a18a00f5f551c0e5cfe1ed021366e307837 Align memcpy post-store SP reads with exported temporaries; 7	5	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyPostStore.lean

e8cf9797e60fea91a4383fbd5d613c238e306139 Align memcpy byte-write proof with exported header temporary; 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyByteWrite.lean

72b1ba08110ac6913a6b04ac28fc3b0172c49d63 Align memcpy suffix preservation with exported component interfaces; 13	16	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyStoreSuffix.lean

4189acbd49424b2ed18b03b3a41094b190878316 Align memcpy transfer setup with exported tag and pointer results; 16	14	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferSetup.lean

Checks: suffix=1, closure2=1, closure=1, poststore=1, dependents=1, transfer2=0, bytewrite=0, transferdeps=1, flag=0, tagbyte=0, suffix2=0, transfer=1, loop=1.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: Seven proof modules compile and are pushed. The latest closure (closure2.rc=1; closure2.log) reaches Arm64MemcpyTransferLoop.lean. Its noncomputable-only candidate failed at :103, :160-161 and :214 (loop.log). The actual exported loop has advance inside the body and Sskip as its loop increment; the old proof models advance as the loop increment. Start at kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferLoop.lean:20-50, :98-103, :159-164 and :189-214. Use transferloop-boundary.json, inspect-loop.log and transferloop-pending.patch under /workspaces/kprog-raw/formal139/. The pending patch adds noncomputable section only; shared source is restored to its committed contents. Peel the nested selector/store guard, thread the actual advance continuation, and prove its step/exit path before composing the transfer loop. Check its direct dependents, rerun closure.sh with fresh names, then start full.sh detached when closure passes. Full lake build and make check were not started because closure fails. Full M5 O1/O2/O4 obligations remain open; scoped witnesses stay 4/1/1. M6 retains 662 retired paths absent and 1240 frozen hashes unchanged, with prior cleanup-log.md:393 entries. No additional removals and no background jobs.

Background jobs: {}

Receipt: kprog/formal/results/m5-m6-formal139-20261205/.
