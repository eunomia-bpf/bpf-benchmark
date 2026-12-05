# Exact continuation

The all-slot peak inventory and scalar-width measurement are recorded. Tetragon remains 0/16 accepted. No production change landed, and no new B was loaded or claimed. Both measured frames remain 680 B (704 rounded), with zero narrowed slots.

The cross-block u32 experiment completed. Its results are retained in flow-progress.json and /workspaces/kprog-raw/atetframe31/flow.json.

Start with frame-summary.json, measurements.json, flow.py and flow-progress.json in this receipt. Read the final raw flow.json/flow.rc once available. A zero-u32 result requires no repeat compilation: applying the existing scalar-width transform then changes zero cells. A nonzero result calls for a frame measurement of the saved .flow.mir files before any full generation.

The next compiler step is to distinguish scalar and pointer lifetimes within the 63 mixed register-spill cells before selecting map relocation or further width reduction. Concrete short peak-live spans for post-BZEDvA are cells 514-519: their peak intervals and access evidence are in frame-summary.json, with original instructions in atetframe26/mir/BZEDvA.mir.gz. The existing local u32 proof finds no whole scalar cell, so treating all 504 bytes as scalar would lack the necessary type evidence. Preserve P's comparisons and interval facts when choosing a scalar lifetime, keep pointer representatives typed, and measure the resulting full call chain.

The task worktree was saved and removed through wt.sh drop at 2026-12-05T18:10:21Z. Use a fresh wt.sh worktree for implementation. For a candidate with a reduced chain, generate through that worktree's kprog/verify/gen.py, compare with the latest retained B through bsame.py, and claim/load/add each changed eligible B once. Land only on named-request gains, then handle the other fourteen requests. Existing verdicts stay attached to their recorded objects. The blocker is frame/type-lifetime proof; no stock-checker acceptance was produced here.

The cross-block results prove zero u32 cells for post-BZEDvA and one for post-JJoagQ (cell 0); both narrow zero cells. No extra compilation or load is required for this experiment. All task jobs completed; no background PID remains.
