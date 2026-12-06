Proof commits:
f375c0f214 — align halfword-copy proof with exported statement 1467 (1 insertion, 1 deletion).
e1d5a8d71 — migrate origin-cache execution to arithmetic tag selection (32 insertions, 8 deletions).
Production changes: 0; proof files changed: 2.
Both focused Lean builds passed; all 50 existing theorem names preserved; 6 private lemmas added.
The six predecessor diagnostics are cleared in focused builds.
Origin-cache exact transitions: STACK 34, RETURN 35, inert tags 20.
Full make check at source e1d5a8d717e1faff1cb1aa374edffa9a84df1aa9: running; first new proof obligation: KProgFormal/ClightRefinement/Arm64RegisterReads.lean:686:102 (unsolved goals).
Driver PID: 691669; process inventory: /workspaces/kprog-raw/formal192/processes.txt.
CPUs 16-19; LEAN_NUM_THREADS=2; RUSTUP_HOME=/usr/local/rustup; CARGO_HOME=/usr/local/cargo; cargo bin first on PATH.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Raw logs: /workspaces/kprog-raw/formal192/; full log make-check.log; completion file make-check.exit.
Expected finish: not estimated; make check traverses ordered proof, reference and host checks.
Exact next step: Continue from KProgFormal/ClightRefinement/Arm64RegisterReads.lean:686:102 (unsolved goals), then its dependent diagnostics at 870:56 and 936:56. Inspect the completed make-check.log/make-check.exit before choosing the next dependency group; preserve theorem names and focused-build each migrated proof group.
Blockers: full check reports the first dependent proof obligation at Arm64RegisterReads.lean:686:102; the check still runs under driver PID 691669.
Generated B: 0; comparisons: 0; checker loads: 0; timing runs: 0.
Initial receipt commit: ca692c9a5b0c0fec071927219084dc247f4f576f.
