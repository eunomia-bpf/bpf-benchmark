# formal113 result

All four named modules pass focused Lean checks (4/4), lean -j1 under taskset -c 16-19 and an 8 GiB limit. Four proof commits are pushed on master; proof delta +29/-29. Production changes 0, added admissions 0, new declarations 0, generated B 0, checker loads 0, timing runs 0.

MOVZ zero-register and MOVK ordinary-register correspondence statements now use the actual executed step counts, 175 and 204. The Cilium next-ALU composition binds source statement 1530. Table-write pairs bind source statement 1725 and its exported temporaries. Semantics and imported boundaries are preserved.

Application-named proof inventory (modules/declarations), before -> after:
Cilium: 568/4727 -> 568/4727
BCC: 0/0 -> 0/0
Katran: 0/0 -> 0/0
OTel: 0/0 -> 0/0
Tetragon: 0/0 -> 0/0
Tracee: 0/0 -> 0/0
These are proof inventory counts; application acceptance counts were not changed by this proof-only task.

O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; six witness source hashes match. New complete obligations: 0/0/0. M5 remains open. M6: 662/662 retired paths absent, 1240/1240 frozen hashes match, 140 canonical headers retained; additional removals 0. Existing pushed cleanup-log.md:393 entries apply.

Commits:
dee8eccb1416de7aa43ad1d3dd76b56c5d667335 Follow the current MOVZ zero-register execution length
6a662cd34f618ae3b3ce1233d3207f3f98cf4a12 Follow the current MOVK ordinary-register execution length
230080db953b8ea2b07dc7a0694b8d3f00cc81ce Compose the current exported Cilium next-ALU source sequence
e9edb3b7f44382cf791fad346eb117d14b5fbb64 Bind Cilium table writes to the current exported source and temporaries

Background package driver PID 733321; started 2026-12-05T10:26:26Z; estimated finish 2026-12-05T11:26:26+00:00. It runs lake build then make check with LEAN_NUM_THREADS=2 under taskset -c 16-19.
Logs: /workspaces/kprog-raw/formal113/full-close.log and /workspaces/kprog-raw/formal113/check-close.log.
Completion files: full-close.rc, check-close.rc and build-end.txt. Source snapshot: /workspaces/kprog-raw/formal113/check-source.txt; per-module checked hashes are in verified-sources.json.

Exact next step: fix KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextPair.lean:73, Arm64MovKeepNative.lean:132 and Arm64CiliumCallerExit.lean:128 in dependency order. Read the first matching error context in full-close.log, use the four checked modules as current dependencies, and commit each focused Lean check that passes. Then start lake build and make check detached and recount O1/O2/O4. Preserve shared dirty paths and retained verdicts.

The package driver completed: lake build exit 1; make check exit 2. The three downstream modules above block whole-package acceptance and M5 closure. No independent infrastructure blocker.

Package statuses at receipt: {'full-close': 1, 'check-close': 2}.

Observed package diagnostics:
error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigNextPair.lean:73:32: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64CiliumCallerExit.lean:128:4: Type mismatch
error: KProgFormal/ClightRefinement/Arm64MovKeepNative.lean:132:16: Application type mismatch: The argument
error: build failed
