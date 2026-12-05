# Exported memcpy byte mask contract migration

977d609f21922399da4d04bd7af40638e0eb3852 Align memcpy byte mask proof with exported Clight temporary; 2	2	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyStoreMask.lean

d2bc0f8eb4019ddfbef3df4e7d1fb58a4cb10535 Align memcpy store action proof with exported Clight identifiers; 6	6	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyStoreAction.lean

def0830a93feb0eeb890e1e0b73a72c7e6a0f5db Compose memcpy store prefix against exported continuation; 8	6	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyStorePrefix.lean

923d8b7c94319364ccd1c7495f37b5ed80db7a39 Align memcpy tag setup proof with exported header temporary; 3	3	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTagSetup.lean

0e2e6e3790aebffb85021820cdc411890dd9e19a Align memcpy volatile tag proof with exported load temporary; 5	5	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTagWrite.lean

Checks: action2=0, mask=0, tagframe=0, closure2=1, closure=1, action=1, dependents2=0, tagwrite=0, dependents=1.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: Five exported memcpy proof modules compile (mask 439 jobs, action 440, store-prefix/tag-setup 467, tag-write/tag-frame 468). All five proof repairs are now published. The original tag-write commit 054d4b10cd4875bebf4fc224624c598d5c7038e6 was republished as 0e2e6e3790aebffb85021820cdc411890dd9e19a with identical checked source. The earlier oversized-file push rejection is resolved in the shared branch; receipt 36e81a189186c7b08126e2bccd5498f61a0d5acb pushed successfully. Closure2 status: 1; PID 148717; log /workspaces/kprog-raw/formal138/closure2.log. First error: error: KProgFormal/ClightRefinement/Arm64MemcpyFlagMemory.lean:61:22: Application type mismatch: The argument. Read closure2.rc/log; fix the first failing Lean module and check its direct dependents, then rerun closure2.sh with fresh output names. On closure success, start /workspaces/kprog-raw/formal138/full.sh detached to run full lake build and make check. Start at kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyFlagMemory.lean:61 and :85, using the type-mismatch context in closure2.log; then check its direct dependents. Later recorded failures include Arm64MemcpyTagLoop.lean, Arm64MemcpyByteGates.lean and Arm64MemcpyPostStore.lean. Closure2 exited; no background jobs remain. Full M5 O1/O2/O4 obligations remain open; scoped witnesses stay 4/1/1. M6: 662 retired paths absent and 1240 frozen hashes unchanged; cleanup-log.md:393 records the retirement. No additional removals needed.

Background jobs: {}

Receipt: kprog/formal/results/m5-m6-formal138-20261205/.
