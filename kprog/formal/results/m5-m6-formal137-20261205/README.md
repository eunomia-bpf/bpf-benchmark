# Exported memset return contract migration

e92df810acfc4d044ec5e3b1271d3f8e6211050d Align memset return contract with final transfer counter; 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetClobberEntry.lean; 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetClobberFlagsComplete.lean; 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetClobberRegisterComplete.lean; 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetClobberReturn.lean; 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetClobberVectorsComplete.lean; 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetFlagClobber.lean; 2	2	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetReleaseComplete.lean; 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetReleaseTagComplete.lean

Checks: predecessor-return=0.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: The eight counter-eight return contracts passed the predecessor return check (417 jobs), were committed and pushed as e92df810acfc4d044ec5e3b1271d3f8e6211050d. Closure is running under PID 137515. First read /workspaces/kprog-raw/formal137/closure.rc and closure.log. Fix the first failing KProgFormal/ClightRefinement module, commit it with csub/commit.sh, and rerun /workspaces/kprog-raw/formal137/closure.sh. On closure success, start /workspaces/kprog-raw/formal137/full.sh detached; it records full.log/full.rc and check.log/check.rc. M6 remains complete; cleanup-log.md:393 records the 662 removals. Complete O1/O2/O4 obligations remain open; retained scoped witnesses are 4/1/1. The task ends while only the existing closure job remains pending, as COMMON.md requires.

Background jobs: {"closure": {"pid": 137515, "state": "Ss", "output": "/workspaces/kprog-raw/formal137/closure.log", "expected_finish_utc_estimate": "2026-12-05T19:39:48.283672+00:00"}}

Receipt: kprog/formal/results/m5-m6-formal137-20261205/.
