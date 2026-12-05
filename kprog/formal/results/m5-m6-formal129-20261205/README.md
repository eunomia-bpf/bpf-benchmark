# Exported memcpy proof transition migration

5 proof commits pushed. Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Per-application proof inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Program acceptance counts unchanged.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}. M5 remains open pending closure and full build/check.

M6: 662 retired paths absent; 1240 frozen files checked; changed frozen files 0; canonical C headers 140. Additional removals 0; cleanup-log.md:393 prior retirement entries apply.

f6d608be50088ce67e146eddee83127859647576 Correct exported memcpy program-entry transition count; proof 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyProgramEntry.lean

2c0f993101e1bd878a954eabc64de05350647776 Align memcpy stack setup with exported math-loop statement; proof 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyStackSetup.lean

33542578103840b5efa639dc70b2d375da1a8e86 Align memcpy destination-tag proofs with exported temporaries; proof 17	17	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyDestinationTag.lean

3e09c346c7fe5b346261c6f2ea30a715411536ad Compose memcpy tag continuation directly with ABI reading; proof 12	83	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyArmSelect.lean

9132393cef91825225ee815f2120b92dd0f8e91d Migrate memcpy ABI reading to the exported continuation; proof 15	15	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyAbiRead.lean

Focused checks and closure: {"entry": {"exit": 0, "log": "/workspaces/kprog-raw/formal129/entry.log"}, "stack": {"exit": 1, "log": "/workspaces/kprog-raw/formal129/stack.log"}, "stack3": {"exit": 0, "log": "/workspaces/kprog-raw/formal129/stack3.log"}, "abiread": {"exit": 0, "log": "/workspaces/kprog-raw/formal129/abiread.log"}, "stack2": {"exit": 1, "log": "/workspaces/kprog-raw/formal129/stack2.log"}, "closure": {"exit": 1, "log": "/workspaces/kprog-raw/formal129/closure.log"}, "direct": {"exit": 1, "log": "/workspaces/kprog-raw/formal129/direct.log"}, "armselect2": {"exit": 0, "log": "/workspaces/kprog-raw/formal129/armselect2.log"}, "flagmemory": {"exit": 1, "log": "/workspaces/kprog-raw/formal129/flagmemory.log"}, "tag": {"exit": 1, "log": "/workspaces/kprog-raw/formal129/tag.log"}, "armselect": {"exit": 1, "log": "/workspaces/kprog-raw/formal129/armselect.log"}}

Background jobs: {}

Exact next step: migrate error: KProgFormal/ClightRefinement/Arm64MemcpyStackRoute.lean:25:2: original memcpy arm0/SP route changed. Start from its Lean file and /workspaces/kprog-raw/formal129/closure.log; check direct dependents, rerun closure under a fresh output name, then launch /workspaces/kprog-raw/formal129/full.sh when closure passes.

Continuation details: Continue Arm64MemcpyStackRoute.lean:25. Its old exported statement 119 now describes tag clearing rather than the stack route. Extract the actual start from Arm64MemcpyAbiRead.stack and eliminate the removed ___a64_mwr_arm guard; propagate the actual temporary names and counts. Check Arm64MemcpyDestinationRoute as its direct dependent. The uncommitted FlagMemory count propagation is retained in flagmemory-pending.patch and removed from the working tree; apply it only after its dependencies pass. Rerun closure, then start full.sh detached when closure passes.

Receipt files: kprog/formal/results/m5-m6-formal129-20261205/.
