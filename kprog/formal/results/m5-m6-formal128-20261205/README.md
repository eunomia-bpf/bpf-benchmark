# Exported memcpy proof transition migration

5 proof commits pushed. Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Per-application proof inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. Program acceptance counts unchanged.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}. M5 remains open pending closure and full build/check.

M6: 662 retired paths absent; 1240 frozen files checked; changed frozen files 0; canonical C headers 140. Additional removals 0; cleanup-log.md:393 prior retirement entries apply.

da17aaf12d4c051b7fe6a62966e567bdfbd1f032 Correct the exported memcpy length-call transition count; proof 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyLengthCall.lean

4c4d0dda30919cfa448c61b97406d10d7b7fdd32 Propagate the exported memcpy length-call count through packet state; proof 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyLengthState.lean

f9eede6811a898f8ff759033e22d34c121e46913 Correct exported memcpy length-read and entry transition counts; proof 3	3	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpySource.lean

8d92c98dc63b858807189c0f8772c14736e54366 Align memcpy source-tag proofs with exported temporary identifiers; proof 15	15	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpySourceTag.lean

a146f3ceb40989c5fcc96239570c573cc1ed9161 Propagate the exported memcpy entry count to the copy loop state; proof 1	1	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyLoopState.lean

Focused checks and closure: {"length": {"exit": 134, "log": "/workspaces/kprog-raw/formal128/length.log"}, "loopstate": {"exit": 0, "log": "/workspaces/kprog-raw/formal128/loopstate.log"}, "closure4": {"exit": 1, "log": "/workspaces/kprog-raw/formal128/closure4.log"}, "source2": {"exit": 0, "log": "/workspaces/kprog-raw/formal128/source2.log"}, "closure2": {"exit": 1, "log": "/workspaces/kprog-raw/formal128/closure2.log"}, "closure": {"exit": 1, "log": "/workspaces/kprog-raw/formal128/closure.log"}, "state": {"exit": 0, "log": "/workspaces/kprog-raw/formal128/state.log"}, "source": {"exit": 1, "log": "/workspaces/kprog-raw/formal128/source.log"}, "length2": {"exit": 0, "log": "/workspaces/kprog-raw/formal128/length2.log"}, "closure3": {"exit": 1, "log": "/workspaces/kprog-raw/formal128/closure3.log"}, "sourcetag": {"exit": 0, "log": "/workspaces/kprog-raw/formal128/sourcetag.log"}}

Background jobs: {}

Exact next step: migrate error: KProgFormal/ClightRefinement/Arm64MemcpyProgramEntry.lean:82:23: Application type mismatch: The argument. Start from its Lean file and /workspaces/kprog-raw/formal128/closure4.log; check direct dependents, rerun closure under a fresh output name, then launch /workspaces/kprog-raw/formal128/full.sh when closure passes.

Initial focused launch exit 134: thread creation failed under an added virtual-memory limit. The documented launcher completed the focused check; both logs are retained.

Receipt files: kprog/formal/results/m5-m6-formal128-20261205/.
