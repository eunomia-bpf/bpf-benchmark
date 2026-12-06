Proof-only reader/caller migration; production lines changed: 0; proof lines: 29 insertions, 26 deletions.
2832a309dce73d9c792ccb0caf5c48e2e7c7a1ef Migrate reader and caller composition step counts
a2ee8fbda8eae4b41e7a3c8f1824042b211a0045 Migrate generated statement and temporary layouts in reader proofs
Original full-build inventory: 31 errors across 10 modules; 18 covered by passing focused builds across 8 migrated modules.
All 61 theorem names in the migrated modules are preserved.
CNEG scalar/warm counts: 85/103 -> 86/104; register-add rights: 473 -> 475; compare caller: 417 -> 419; multiply call: 437 -> 440; ORN RHS: 126 -> 127.
CSEL input temporaries, return-guard statement selection and XDP pointer/context observations match current generated source.
Application modules/theorems before -> after: Cilium 571/4787 -> 571/4787; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0 (retained formal175 accounting; names unchanged).
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1 (retained formal175 accounting).
Focused count/layout builds: exit 0, 333/889 jobs; taskset 16-19, LEAN_NUM_THREADS=2.
Full build: 1; source a2ee8fbda8eae4b41e7a3c8f1824042b211a0045; observed proof errors: 19 at receipt capture.
Make check: not started; runs only after full build passes.
First remaining obligation: error: KProgFormal/ClightRefinement/Arm64MulNativeCall.lean:59:51: Application type mismatch: The argument
Exact next step: update Arm64MulNativeCall.lean's 437-step statement to compose the proved 440-step Arm64MulCall run, preserving theorem names; focused-build and commit. Then migrate the current error inventory in full-errors.json in dependency order, including CNEG generated temporary references, XDP reader-return counts, kernel-provider register layout, label2c's forward/fallthrough loops and label30's fault-loop source reference. Rerun full lake build followed by make check after the grouped migrations.
Background driver PID: 585017; finished; child lake/check inherits taskset 16-19 and LEAN_NUM_THREADS=2.
Expected stage finish if still running: within 10 minutes (estimate); output /workspaces/kprog-raw/formal185/attempt1-full.rc then attempt1-check.rc on success.
Raw evidence: /workspaces/kprog-raw/formal185; archived log contents are a snapshot at receipt capture.
Generated B: 0; B comparisons: 0; checker loads: 0; timing runs: 0.
