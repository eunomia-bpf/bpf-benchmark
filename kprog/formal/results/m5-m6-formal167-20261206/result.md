Proof-only byte post-call and fault-observation migration.
051637203679a8c27d4b67338467eab75efe914d Align the byte post-call proof with the current fault guard and writer tail
5d57e9269346883dbdf6bb2e009a93272dd09421 Carry the current fault observation through the byte reader and writer proofs
6003c5572efc70b695c2812d702eb54684a5322b Align the label18 byte reader statement with its current temporary
522254d39ecdd01a021131d95ee9965806e4bb61 Migrate the byte branch reader, call and flag proofs to the current export
2a6839fa32e848b1cc63c3dacaced3b48182c46d Account for the current reader step in the byte branch composition
Production changes: 0. Generated B: 0; comparisons: 0; checker loads: 0; timing runs: 0; new admissions: 0.
Post focused build passed: actual 12-step guarded post-index path and 18-step exit; all 10 prior Post theorem names retained. The first commit message’s count of 12 names means 10; its step count is 12.
Changed-module source inventory: all 83 prior theorem names retained, six added. Cilium modules/theorems 570/4757 -> 570/4763; BCC, Katran, OTel, Tetragon, Tracee 0/0 -> 0/0 each. O1/O2/O4 4/1/1 -> 4/1/1. Inventory includes each checked source candidate until its passing commit appears above.
Statuses: {"post": 0, "reader": 1, "reader2": 1, "reader3": 1, "reader4": 0, "cbzentry": 0, "cbzread": 1, "cbz2": 0, "closure167": 1, "closure167b": 1, "cbzpair": 0, "closure167c": 1, "full": null, "check": null}. Active jobs: {"focused-branch": null, "ordered-driver": null, "continuation-driver": null}.
Next: fix error: KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByteSecondWidth.lean:15:86: Application type mismatch: The argument; then continue closure, full lake build and make check in order.
All recorded jobs have exited.
Outputs: /workspaces/kprog-raw/formal167; proof receipt /workspaces/repository/kprog/formal/results/m5-m6-formal167-20261206. No task worktree created.
