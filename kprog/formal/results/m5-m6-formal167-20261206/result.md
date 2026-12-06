Proof-only byte post-call and fault-observation migration.
051637203679a8c27d4b67338467eab75efe914d Align the byte post-call proof with the current fault guard and writer tail
5d57e9269346883dbdf6bb2e009a93272dd09421 Carry the current fault observation through the byte reader and writer proofs
Production changes: 0. Generated B: 0; comparisons: 0; checker loads: 0; timing runs: 0; new admissions: 0.
Post focused build passed: actual 12-step guarded post-index path and 18-step exit; all 10 prior Post theorem names retained. The first commit message’s count of 12 names means 10; its step count is 12.
Fault observation source inventory: all 21 prior theorem names retained, six added. Cilium modules/theorems 570/4757 -> 570/4763; BCC, Katran, OTel, Tetragon, Tracee 0/0 -> 0/0 each. O1/O2/O4 4/1/1 -> 4/1/1. Inventory includes the fault candidate until its passing commit appears above.
Statuses: {"post": 0, "reader": 1, "reader2": 1, "reader3": 1, "reader4": 0, "closure167": 1, "full": null, "check": null}. Active jobs: {"ordered-driver": null}.
Next: fix error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteCBZEntry.lean:101:62: Application type mismatch: The argument; then continue closure, full lake build and make check in order.
Expected next output: closure167.rc within several minutes; full.rc and check.rc follow only after the prior stage passes. The full sequence may take 10–30 minutes or longer.
Outputs: /workspaces/kprog-raw/formal167; proof receipt /workspaces/repository/kprog/formal/results/m5-m6-formal167-20261206. No task worktree created.
