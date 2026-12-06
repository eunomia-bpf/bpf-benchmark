Proof-only migration; production lines changed: 0; proof lines: 7 insertions, 7 deletions.
50b925461f8f894dc663c3a0549a50a4ff3af439 Propagate 211 and 208 move steps through control-entry prefix proofs
943d01ace980537adb0542283d3089a1c1ef97d4 Use generated width temporary 1379 in label30 proofs
Focused Lean builds: both passed; all 10 theorem names preserved; no proof admissions added.
The width call, cast, continuation, result environment and frame theorem use generated temporary 1379.
Full lake build: passed, exit 0, 2432 jobs; source 943d01ace980537adb0542283d3089a1c1ef97d4.
Full-build Lean diagnostics before -> after: 2 -> 0.
make check: exit 2 at kprog/formal/Makefile:6, tools/check_lookup_ambiguity.py:9.
Blocker: cargo test cannot run because rustup has no installed toolchain and no configured default.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Exact next step: provide the workspace Rust toolchain for the Cargo lookup-ambiguity test, then run make check under taskset -c 16-19 and LEAN_NUM_THREADS=2; record its exit and first failing obligation, or success.
Background jobs: none; ordered driver PID 635648 completed both stages and exited after the check failure.
Raw logs and stage exits: /workspaces/kprog-raw/formal189/; committed snapshots: build-evidence.tar.gz.
Generated B: 0; B comparisons: 0; checker loads: 0; timing runs: 0.
Captured UTC: 2026-12-06T06:47:05.644484+00:00
