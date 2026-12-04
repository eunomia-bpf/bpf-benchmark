# formal77 result

66631eeb4c7b5e8db7fb79841db80604faf59fca Migrate caller writer guards to the current exported setup
d14d51d9d1117fd39501ce17fc9329b111bfd1c0 Migrate header vector and full-width RSP proof bindings
c5f908d7d4cdf537fe3b80207aca8f097d4ac8c2 Migrate producer lifetime metadata and caller initializer source
8becada68518ab99c8dbec45c5567ccab20ccadb Migrate storage, release and caller proof consumers to current exports
2517fc766936c483630ea9ae77ed48ea5fffed28 Bind caller writer setup proof to the current Clight identifiers
b16ccb98866b8aeba35a97390179910aff78fd72 Migrate RSP writer and pointer-boundary consumers to current Clight
cd6f0bd1d0136bd99211827dbbe3c957001ea863 Migrate caller table stores and bound their proof elaboration
c4c23129140ceb7bb097f8e7c622f742b21da470 Bind caller slot-30 table initializers to current source parts
252f7ed9822c22cf9d1bf84ffff1127d948164e3 Migrate final caller exit and RSP setup source bindings
395480f782134b052636f7b2aeb7648df4cb55cd Migrate caller entry and writable RSP proof consumers

Production code delta: 0. Proof modules migrated and focused checks passed: 34. Preserved theorem declarations: 249.
The source preservation audit permits identifier rebinding, eight noncomputable sections, and the table-store proof-construction adjustment. Public statement scopes and execution transition counts remain.
Application-named proof source modules/declarations before -> after:
Cilium 568/4717 -> 568/4717.
BCC 0/0 -> 0/0.
Katran 0/0 -> 0/0.
OTel 0/0 -> 0/0.
Tetragon 0/0 -> 0/0.
Tracee 0/0 -> 0/0.
O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; new complete obligations: 0/0/0. The six public type/axiom queries pass; no sorryAx or Lean.ofReduceBool occurs.
M6: all 662 manifest paths remain absent; additional removals 0; all 1240 frozen hashes match; 140 canonical C headers remain.
lake: exit 1, 366.06 seconds, peak PSS 6509645 KiB.
lake2: exit 1, 225.22 seconds, peak PSS 2578146 KiB.
lake3: exit 1, 127.63 seconds, peak PSS 2602494 KiB.
lake4: exit 1, 69.0 seconds, peak PSS 2553137 KiB.
lake5: exit 1, 64.71 seconds, peak PSS 2679631 KiB.
check: exit 2, 76.03 seconds, peak PSS 2648398 KiB.
check2: exit 2, 15.4 seconds, peak PSS 2182847 KiB.
witnesses: exit 0, 1.58 seconds, peak PSS 1042842 KiB.
Whole-package lake build and make check closure remains open.
Exact next step: migrate KProgFormal/ClightRefinement/X86CallFrameClearWord.lean:11 from its nine-command volatile-tagword contract to the actual exported clear source. Inspect X86CallFrameStages.lean and frame-inspect.log: slot 0 has eight commands, ordinary ulong tag-word load/store, and the retained volatile pointer store. Preserve the actual source semantics and adapt downstream proofs; do not change production C or increase the existing resource limits.
The terminal failed-module list and first errors are in blockers.json and the compressed whole-package logs. Newly reached metadata/source-binding failures in that list also remain for the next dependency pass.
Start from X86CallFrameClearWord.lean, X86CallFrameStages.lean, /workspaces/kprog-raw/formal77/frame-inspect.log and the latest lake/check logs.
Active commands: [{'pid': 3363467, 'ppid': 1, 'state': 'Ss', 'elapsed_seconds': 122, 'command': 'bash /workspaces/kprog-raw/formal77/terminal-checks.sh'}, {'pid': 3363469, 'ppid': 3363467, 'state': 'S', 'elapsed_seconds': 122, 'command': 'bash /workspaces/kprog-raw/formal77/build.sh lake6 lake build'}, {'pid': 3363470, 'ppid': 3363469, 'state': 'S', 'elapsed_seconds': 122, 'command': 'python3 /workspaces/kprog-raw/formal77/monitor.py lake6 lake build'}, {'pid': 3363473, 'ppid': 3363470, 'state': 'Ssl', 'elapsed_seconds': 122, 'command': 'lake build'}, {'pid': 3368072, 'ppid': 3363473, 'state': 'Sl', 'elapsed_seconds': 5, 'command': '/root/.elan/toolchains/leanprover--lean4---v4.35.0/bin/lean -DElab.async=false -j1 /workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerMOVContextCall.lean -o /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/Arm64CiliumCallerMOVContextCall.olean -i /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/Arm64CiliumCallerMOVContextCall.ilean -c /workspaces/repository/kprog/formal/.lake/build/ir/KProgFormal/ClightRefinement/Arm64CiliumCallerMOVContextCall.c --setup /workspaces/repository/kprog/formal/.lake/build/ir/KProgFormal/ClightRefinement/Arm64CiliumCallerMOVContextCall.setup.json --json'}, {'pid': 3368098, 'ppid': 3363473, 'state': 'S', 'elapsed_seconds': 3, 'command': '/bin/bash /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean -j1 /workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerCB.lean -o /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/Arm64CiliumCallerCB.olean -i /workspaces/repository/kprog/formal/.lake/build/lib/lean/KProgFormal/ClightRefinement/Arm64CiliumCallerCB.ilean -c /workspaces/repository/kprog/formal/.lake/build/ir/KProgFormal/ClightRefinement/Arm64CiliumCallerCB.c --setup /workspaces/repository/kprog/formal/.lake/build/ir/KProgFormal/ClightRefinement/Arm64CiliumCallerCB.setup.json --json'}, {'pid': 3368101, 'ppid': 3368098, 'state': 'S', 'elapsed_seconds': 3, 'command': 'flock -x 8'}]
Expected finish: 2026-12-04 01:48Z for the continuing full-build pipeline; further reached proof failures may extend it.
No verifier load or timing run was performed.
Snapshot UTC: 2026-12-04T01:42:18.803061+00:00
