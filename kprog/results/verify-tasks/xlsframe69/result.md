Candidate c8b3bf90fa — Restore private discriminator and immutable-frame candidates (209 production lines, 3 freeze rows; saved, not landed).
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Mapped the R7 relation to bb.32216's private-map-offset-200 reload, then to spill2313 and P0x1074. Checked 18 paired reaching definitions across 14,623 blocks; all 24 map200 stores pair with spill2311. Replaced this reload in the retained-MIR diagnostic with exact-low32 spill2311 access. Emitted ALU32 zero extension verified; four immutable-address checks passed.
The changed diagnostic B passed P0x1074 on the path to refusal B186227 / bb.33574 / P0x10cf after 9,139 processed instructions. Entry 480 B, helper 16 B, rounded chain 512 B.
Compared with the previous retained B and xlsframe43: both different. Claim reserved; one load; index add succeeded; lookup retained refusal. Verification source c8b3bf90fa. No pending claims.
Measured next cause: R7 is defined in bb.33452; predecessor bb.33451 repeats the map200 reload into W9 while predicates use spill2311.
Next: restore c8b3bf90fa; generalize paired-store exact-low32 reload recovery including bb.33451; replace predecessor numeric layout choices with dataflow selections in frame_allocation; generate post-LSEu4v through gen.py, compare with latest retained B and xlsframe43, then claim/load only a changed B and land on gain.
Blockers: remaining P0x10cf relation; complete production dataflow-layout integration pending. This session's B is a retained-MIR diagnostic, with no complete gen.py production regeneration.
Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe69-20261206T065027Z. Worktree removed, scratch MIR removed, raw data retained. No background jobs.
Receipt: kprog/results/verify-tasks/xlsframe69/README.md.
