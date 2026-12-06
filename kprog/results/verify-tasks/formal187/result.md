Proof-only migration; production lines changed: 0; proof lines: 87 insertions, 75 deletions.
8cf539cf88e47afc1d06e77a96995ef0c99ecd92 Update composed arm64 proof step counts and provider selectors
d603abe01dfb203fb374f2be682ec39eac37f767 Migrate XDP reader tag proof to current routing order
a824a4a8e90579b76be07306c302e4596760daa2 Migrate forward conditional branch proof continuations
Original inventory: 116 diagnostics across 8 modules; all 8 original modules now pass focused builds.
All 53 theorem names in the 8 original modules preserved; no proof admissions added.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0 (retained formal175 accounting).
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Full-build snapshot: running; source a824a4a8e90579b76be07306c302e4596760daa2; 3 downstream errors observed.
Observed downstream modules: {"Arm64CiliumCallerConfigLdpSequence2c.lean": 2, "Arm64ProgramEntryPostMemoryReturnNative.lean": 1}
Make check: not started; conditional on full-build success.
First remaining obligation: KProgFormal/ClightRefinement/Arm64ProgramEntryPostMemoryReturnNative.lean:90:2: Type mismatch: After simplification, term
Exact next step: after the full stage finishes, migrate PostMemoryReturnNative.lean:88 from count+100 to count+101, then update ConfigLdpSequence2c.lean to consume the actual forward-loop and fall-through goto endpoints from jcc_run, resolving labels in the caller; inventory any further full-build errors before focused builds and commits.
Background ordered driver PID: 613669; full stage running; CPUs 16-19; LEAN_NUM_THREADS=2.
Expected outputs: /workspaces/kprog-raw/formal187/full.rc, full.log, full-source.txt; check.rc/check.log/check-source.txt only after full success. Expected full-stage completion within 10 minutes.
Raw logs, stage drivers, source stamps and error inventories: /workspaces/kprog-raw/formal187; committed archive is a capture-time snapshot.
Generated B: 0; B comparisons: 0; checker loads: 0; timing runs: 0.
Captured UTC: 2026-12-06T06:28:38.451400+00:00
