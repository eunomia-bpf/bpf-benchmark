Candidate tested; no production landing.
Candidate: 81202ac6b77cfe80614f328f12850e6503ca19da (+2/-1 production).
Tetragon named requests: 0/14 accepted before, 0/14 after. 14 successful generations, 14 changed B, 14 stock-checker loads once each.
All now refuse B31217 on a scalar map-lookup key pointer (1143541 processed, stack 472).
Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-xscalar7-20261203T125155Z/.
Exact next step: in a fresh worktree apply that saved candidate, trace P0x16c0's saved [rsp+0xd8] address through P0x1d83/P0x1d8b, and identify the invalidation before changing it.
Start files: kprog/results/verify-tasks/xscalar7/README.md and inventory.tsv; /workspaces/kprog-raw/xscalar7/later-refusal.json and trace_slot.py; kprog/verifier_range_shaping.h; kprog/formal/c/VerifierLoopShaping.h.
Blocker: the later provenance loss still prevents acceptance; no operational blocker.
