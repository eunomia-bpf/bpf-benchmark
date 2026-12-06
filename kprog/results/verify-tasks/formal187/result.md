Proof-only migration; production lines changed: 0; proof lines: 87 insertions, 75 deletions.
8cf539cf88e47afc1d06e77a96995ef0c99ecd92 Update composed arm64 proof step counts and provider selectors
d603abe01dfb203fb374f2be682ec39eac37f767 Migrate XDP reader tag proof to current routing order
a824a4a8e90579b76be07306c302e4596760daa2 Migrate forward conditional branch proof continuations
Original inventory: 116 diagnostics across 8 modules; all 8 original modules now pass focused builds.
All 53 theorem names in the 8 original modules preserved; no proof admissions added.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0 (retained formal175 accounting).
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Full-build completed: exit 1; source a824a4a8e90579b76be07306c302e4596760daa2; 5 downstream errors.
Completed downstream modules: {"Arm64CiliumCallerConfigLdpSequence2c.lean": 2, "Arm64ProgramEntryPostMemoryReturnNative.lean": 1, "Arm64ProgramEntryResultStackRights.lean": 2}
Make check: not started; conditional on full-build success.
First remaining obligation: KProgFormal/ClightRefinement/Arm64ProgramEntryPostMemoryReturnNative.lean:90:2: Type mismatch: After simplification, term
Exact next step: migrate PostMemoryReturnNative.lean:88 from count+100 to count+101, then update ConfigLdpSequence2c.lean to consume the actual forward-loop and fall-through goto endpoints from jcc_run, resolving labels in the caller; propagate the repeated and constant move counts in ResultStackRights.lean; focused-build and commit each group, then rerun full build and make check.
Ordered driver PID 613669 exited after full-build failure; no background jobs remain. CPUs 16-19; LEAN_NUM_THREADS=2.
Completed outputs: /workspaces/kprog-raw/formal187/full.rc (1), full.log, full-source.txt. Make check did not start because the full build failed.
Raw logs, stage drivers, source stamps and error inventories: /workspaces/kprog-raw/formal187; committed archive includes the completed full-build log.
Generated B: 0; B comparisons: 0; checker loads: 0; timing runs: 0.
Captured UTC: 2026-12-06T06:28:38.451400+00:00
