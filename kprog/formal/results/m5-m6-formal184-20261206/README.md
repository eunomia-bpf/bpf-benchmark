Proof-only register-add caller composition migration.
0cb68559ffced9277710e6eeff395285dc5f1e05 Migrate register-add caller composition step count
Production lines changed: 0. Proof lines changed: 1 insertion, 1 deletion.
First prior failure: Arm64ProgramEntryAddRegisterNative.lean:61:50, InternalRun 2 + 471 + 2 versus 473; theorem count updated to 475.
The corresponds theorem name is preserved (1/1).
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1 (retained formal175 accounting).
Focused module build: exit 0 (305 jobs).
Closure at 9caf5c64f7876f8fb2b72bf12709d38de353c56e: exit 0 (retained formal183 result).
Full build at 9caf5c64f7876f8fb2b72bf12709d38de353c56e: exit 1; first failure migrated above.
Generated B: 0; B comparisons: 0; checker loads: 0; timing runs: 0.
full: 1; source 0cb68559ffced9277710e6eeff395285dc5f1e05; log /workspaces/kprog-raw/formal184/attempt1-full.log
check: not started; source None; log /workspaces/kprog-raw/formal184/attempt1-check.log
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64CnegReadEntry.lean:200:4: Type mismatch: After simplification, term
Raw evidence: /workspaces/kprog-raw/formal184; full and check exit files appear when each stage finishes.
Background driver PID: 576225; exited with status 1. No active background jobs.
Exact next step: Migrate Arm64CnegReadEntry.lean at line 200 (InternalRun 8 + 74 + 4 = 86 versus stated 85), retaining all theorem names; its next error is line 206 (8 + 92 + 4 = 104 versus stated 103). Focused-build and commit, then run full lake build followed by make check under taskset -c 16-19 with LEAN_NUM_THREADS=2.
Remaining full-build proof errors: 31; make check has not started.
