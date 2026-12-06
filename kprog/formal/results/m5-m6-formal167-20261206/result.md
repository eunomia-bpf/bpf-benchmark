Proof-only byte post-call and fault-observation migration.
051637203679a8c27d4b67338467eab75efe914d Align the byte post-call proof with the current fault guard and writer tail
5d57e9269346883dbdf6bb2e009a93272dd09421 Carry the current fault observation through the byte reader and writer proofs
6003c5572efc70b695c2812d702eb54684a5322b Align the label18 byte reader statement with its current temporary
522254d39ecdd01a021131d95ee9965806e4bb61 Migrate the byte branch reader, call and flag proofs to the current export
Production changes: 0. Generated B: 0; comparisons: 0; checker loads: 0; timing runs: 0; new admissions: 0.
Post focused build passed: actual 12-step guarded post-index path and 18-step exit; all 10 prior Post theorem names retained. The first commit message’s count of 12 names means 10; its step count is 12.
Changed-module source inventory: all 80 prior theorem names retained, six added. Cilium modules/theorems 570/4757 -> 570/4763; BCC, Katran, OTel, Tetragon, Tracee 0/0 -> 0/0 each. O1/O2/O4 4/1/1 -> 4/1/1. Inventory includes each checked source candidate until its passing commit appears above.
Statuses: {"post": 0, "reader": 1, "reader2": 1, "reader3": 1, "reader4": 0, "cbzentry": 0, "cbzread": 1, "cbz2": 0, "closure167": 1, "closure167b": 1, "full": null, "check": null}. Active jobs: {"focused-branch": null, "ordered-driver": null, "continuation-driver": 363460}.
Next: fix error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteCBZPair.lean:101:4: Type mismatch; then continue closure, full lake build and make check in order.
Expected next outputs: cbz2.rc and closure167b.rc within several minutes; full.rc and check.rc follow only after the prior stage passes. The full sequence may take 10–30 minutes or longer.
Outputs: /workspaces/kprog-raw/formal167; proof receipt /workspaces/repository/kprog/formal/results/m5-m6-formal167-20261206. No task worktree created.
