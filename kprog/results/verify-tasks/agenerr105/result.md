Candidate 6de072b82418e7fb77dbdf577a1d810353f7b453 Keep the saved arm64 scalar tag in its own logical slot; generation running, landed=none.
Tracee named 2/3 -> pending (2/3 retained); post-xKDiTz 0/1 -> pending.
Previous B at 376970aec9 refused at B13134, P0x4f08, processed=4593648; no repeated claim or load.
Validation: 307200 layout updates across 512 capacities and BPF macro compilation passed.
PIDs: generation=702804, pipeline=702806, transfer server=702805. Expected finish near 2026-12-06T07:51Z.
Outputs: /workspaces/kprog-raw/agenerr105/finalize.done, records.json, receipt-commit.log.
Next: Read finalize.done and receipt-commit.log; summarize the single changed-B verdict using vlog.py. The pipeline compares with bsame.py, uses the verdict-index claim/add protocol, and lands on gain or saves and drops on refusal. If refused, map the new first refusal to P and make the next measured lowering change.
Blockers: none; detached generation and verification pipeline running.
