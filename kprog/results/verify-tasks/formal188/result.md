Proof-only migration; production lines changed: 0; proof lines: 23 insertions, 7 deletions.
024167a9144c49d20ad0547bf5ba4217c5d4b72b Update post-memory return proof composition to 101 terminal steps
0c8cecb962bf109a2e46bf257103eebb1bdad5b5 Compose caller branch proofs with generated forward-loop continuations
f04b0f03f1044020c659182eed68608cdc7574c6 Propagate repeated and constant move proof step counts
Focused Lean checks: all three modules passed; 5 original errors resolved; all 7 theorem names preserved; no proof admissions added.
Branch endpoints: taken goto uses the generated forward-loop continuation; fall-through resolves its generated label and exits both loops into landing (callCont K').
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
full: complete; exit 1; source f04b0f03f1044020c659182eed68608cdc7574c6; log /workspaces/kprog-raw/formal188/full.log
check: not started; exit None; source None; log /workspaces/kprog-raw/formal188/check.log
Full-build error count before -> after: 5 -> 2 (the 5 original diagnostics resolved; 2 newly exposed downstream diagnostics).
Exact next step: propagate the 211/208 move counts through Arm64ProgramEntryResultStackControlEntry.lean:618 (original left prefix observation changed), then migrate Arm64CiliumCallerConfigLdpWidth30.lean:42 setWidth to the actual generated temporary/cast; focused-build each, commit, then rerun ordered full build and make check.
Background jobs: none; ordered driver exited 1 after the full build. Make check did not start.
Raw outputs and stage exit files: /workspaces/kprog-raw/formal188/.
Generated B: 0; B comparisons: 0; checker loads: 0; timing runs: 0.
Captured UTC: 2026-12-06T06:38:50.129896+00:00
