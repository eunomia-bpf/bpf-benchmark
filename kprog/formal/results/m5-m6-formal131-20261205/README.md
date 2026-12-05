# Exported memcpy proof migration

4d437d40e3d054f91b571d320aa2a763097b0ea1 Prove the current exported memcpy R0 pointer route; 28	26	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyPointerRoute.lean

f3447b4de18ea2fad81173f09fecea757e7e1260 Align the exported memcpy reader-call return temporary; 4	4	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadCall.lean

2bab815413855cab194747dee3f3262a8de4a003 Compose the current exported memcpy destination route; 29	37	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyDestinationRoute.lean

31f3de8632934f81e4497f01d8198ef2eea6f9d1 Align the exported memcpy store-index bias temporary; 3	3	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyStoreIndex.lean

753828cdc4296559b65f1a112e282f4b67857614 Unfold the current exported memcpy reader offset branches; 4	4	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadOffset.lean

10387d91d1903121fba427c2f7f099d0f2a03e18 Align the exported memcpy reader tag-load temporaries; 15	15	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadTag.lean

Checks: readtag=0, pointer2=0, pointer=1, storeindex=0, readoffset=0, closure=1, direct2=0, direct=1, dependents3=1, dependents2=1, inspect-select=0, dependents=1, readcall=0.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: Migrate Arm64MemcpyReadSelect.lean:23 from its obsolete selection loop to the current exported Arm64MemcpyReadTag.afterTag structure: afterTag is a sequence whose head is a sequence of setup and an if on _t'68; the yes branch is a loop, the no branch a sequence, and the outer tail assigns _result from ___a64_memory_value. Start from inspect-select.lean/log and closure.log. Then migrate each next dependency (Arm64MemcpyReadCaller still names the old _t'29 result; current reader result is _t'27). Check direct dependents and rerun closure.sh; on a passing closure start full.sh detached, record its PID/output paths, and end. Preserve formal129/flagmemory-pending.patch. M5 remains open until full lake build and make check pass.

Background jobs: {}

Receipt: kprog/formal/results/m5-m6-formal131-20261205/.
