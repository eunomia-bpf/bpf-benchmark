Proof commits:
3b72b538db — align memcpy advanceBody with current exported statement 112 (1 insertion, 1 deletion).
94c543a1ac — align read_none with the exact 58-transition execution (3 insertions, 3 deletions).
Production changes: 0; proof files changed: 2.
Both focused Lean builds passed; all 7 theorem names preserved.
First full make check: exit 2; memcpy advance obligation passed; 7 proof diagnostics remained across 3 modules.
Latest make check at source 94c543a1acded257506812e1de37d5f10451b650: finished with exit 2.
Rust lookup-ambiguity regression: passed. CPUs 16-19; LEAN_NUM_THREADS=2; recorded Rust homes retained.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Raw logs: /workspaces/kprog-raw/formal191/; latest log make-check-2.log; exit file make-check-2.exit.
PID inventory: /workspaces/kprog-raw/formal191/processes.txt.
Expected finish: not estimated; the check runs through its ordered proof, reference and host checks.
Exact next step: Fix KProgFormal/ClightRefinement/Arm64CiliumCallerConfigHalfCopy.lean:21 (actual label30 halfword copy changed); preserve theorem names, focused-build the changed proof group, commit it, then rerun make check with the recorded environment.
Blockers: latest check has a proof obligation recorded in stages.json.
Generated B: 0; comparisons: 0; checker loads: 0; timing runs: 0.
