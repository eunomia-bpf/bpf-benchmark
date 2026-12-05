# Exported memcpy proof migration

2f5515c15ade8d614976ceb0d0638c2e45cb1567 Prove the exported memcpy fallback source selection; 20	10	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadSelect.lean

ab586897a28d2c097a1e117c282f34575299139e Prove the current exported memcpy XDP context gate; 16	16	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadContext.lean

52b93d8c68473c29e97f6ea531cf8dd6639f0fa3 Prove the current exported memcpy ABI context gate; 12	12	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadAbiContext.lean

7545b5f9e02d823da9790229659f9a4a67a03ca0 Compose context gates before memcpy source selection; 3	3	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadContextFlow.lean

b982c977ea8189027b7291cb262c3702876c0e12 Prove the exported memcpy base and tag dispatch guards; 91	54	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadDispatch.lean

da3e16fbca3fefa39cabaef49b8ee4433cb95c05 Align exported memcpy pointer-load temporaries; 15	15	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadPointer.lean

ef372b072731d9d5b90e87a610f6730bcacb42da Transport memcpy inputs through reordered context and dispatch setters; 16	5	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadInputs.lean

c1f3d15d74df4c776f4d829038eb23de0abe81f5 Prove memcpy index setup under the exported read-loop continuation; 10	13	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadIndex.lean

312119ee6c6a204330e7b74cc8bbc5a6e4388b9f Prove the exported memcpy byte-read pointer temporary; 5	6	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadByte.lean

d80ee586c7df8acc32636eab33630f055b335561 Retain the exported memcpy read-loop continuation; 5	20	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadObserve.lean

236774a07b93c6e6d95a7b1ef07ab85fa6cbfbe3 Align exported memcpy post-read SP temporaries; 9	7	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadSpCheck.lean

a0e68c74e4d021621c5ed6abd7527c2f2b52624e Prove exported memcpy nested-loop exits and result copy; 13	20	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadSwitchExit.lean

d77891afe84e7e44d6fc070b85cb013723eea3cf Compose the reordered exported memcpy reader prefix; 30	19	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadPrefix.lean

fcddc1d754921b54f00e45047cc74c7d1c8d22bb Retain the exported memcpy result setter as proof data; 2	0	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadReturnSource.lean

9350fdf85ad7d47347b96ffcc8f5b9440f06cef3 Transport the current exported memcpy read-case temporaries; 5	3	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadCase.lean

042948f20b680ac045c9fdb2c7ffd18e3292e49d Compose the current exported memcpy reader body; 2	0	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadBody.lean

5535c7a30b0583657046c90af607f49ce9565c46 Align the exported memcpy reader caller return temporary; 7	5	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadCaller.lean

Checks: select3=1, pointer=1, readpaths2=1, readpaths6=1, inspect-one=0, readpaths3=1, readpaths4=1, readpaths5=1, readpaths=1, inputs=0, inspect-dispatch=0, readpaths7=0, select2=1, inspect=0, select=1, dispatch=1.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: Read closure.rc and closure.log. closure-driver.sh starts full.sh automatically on closure exit 0; then read full.rc/check.rc and full.log/check.log. M5 remains open until lake build and make check pass. For a failing closure, migrate its first failing exported-source proof and check direct dependents. Preserve formal129/flagmemory-pending.patch. All formal132 edited proof files passed the focused ReadCaller dependency build (readpaths7.rc=0); no pending proof edits.

Background jobs: {"closure": {"pid": 12309, "state": "Ss", "output": "/workspaces/kprog-raw/formal132/closure.log", "expected_finish_utc_estimate": "2026-12-05T17:18:17.455919+00:00"}}

Receipt: kprog/formal/results/m5-m6-formal132-20261205/.

Runtime handoff: Finalization encountered a Kubernetes backend 502, then container not found (dev). git and python3 became available during initialization; the final two proof commits and the recount completed. A later call again lacked python3. Proof sources and logs remain on the PVC. readpaths7.rc=0 records the focused ReadCaller dependency build before the restart.
