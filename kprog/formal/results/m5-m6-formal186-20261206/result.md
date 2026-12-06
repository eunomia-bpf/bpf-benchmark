Proof-only source-layout and composition migration; production lines changed: 0; proof lines: 51 insertions, 45 deletions.
60c470366cd40489f563add137648be4f16b8e80 Propagate reader and MUL proof migrations through callers
671a320774f61ba833c00b7f57b4471bec89df22 Migrate label2c proof decomposition to forward fallthrough loop
8dc165c354c3c3a71b23e481a0a7d7acfe16aba7 Migrate CNEG and label30 fault-loop source references
60a3be9e0a78715b4bf5521db754b6951b966e07 Migrate native MUL and terminal-reader proof composition
Original full-build inventory: 19 errors; all seven original failing modules pass focused builds.
Focused modules: 13; all 62 theorem names preserved; focused stages 929/1029/1160/1078 jobs pass.
Full-build inventories: 19 before; 24 after the first seven modules; 110 downstream proof errors observed at capture.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0 (retained formal175 accounting).
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1.
Latest full build: running; source 60c470366cd40489f563add137648be4f16b8e80; make check: not started, conditional on full-build success.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64ProgramEntryMulCallRights.lean:63:50: Application type mismatch: The argument
Exact next step: migrate Arm64ProgramEntryMulCallRights.lean:63 from the stated 441 steps to the proved 444 steps; focused-build and commit. Then propagate the terminal-return counts and noncomputable proof selectors from attempt2-errors.json, and migrate Arm64CiliumCallerConfigLdpJccRun to the actual forward/fallthrough loop with caller label resolution. Retain all theorem names; rerun full lake build and then make check.
Background driver PID: 598829; running; taskset 16-19, LEAN_NUM_THREADS=2.
Expected output: /workspaces/kprog-raw/formal186/attempt2-full.rc and attempt2-check.rc on success; expected finish within 10 minutes if still running.
Raw logs and build/error inventories: /workspaces/kprog-raw/formal186; committed archive is a snapshot at receipt capture.
Generated B: 0; B comparisons: 0; checker loads: 0; timing runs: 0.
