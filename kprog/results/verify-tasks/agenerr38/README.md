# Arm64 Tracee copy-helper verdict collection

Tracee named cohort: 0/3 accepted before; 0/3 after. Requests: post-BYpc61, post-JKA8lH, post-xKDiTz.

All three B generated at 14517c03f7bd0d3aed6905a20742fb43dad337e8 differ from their retained agenerr36 B. The agenerr37 driver claimed each changed B, loaded it once, and indexed its refusal. This session collected those results and compared all three pairs with bsame.py without further acceptance loads. Every request processed 16,777,217 instructions; post-BYpc61 and post-JKA8lH stopped at B26249, post-xKDiTz at B29103. Reported stack: 440+0 bytes.

The candidate commits 9a98b6ef70, f4fd44a7e6 and 14517c03f7 remain unlanded. The agenerr37 worktree was saved and dropped at 2026-12-05T16:11:04Z. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-agenerr37-20261205T161104Z/.

One permitted diagnostic of the indexed post-BYpc61 B runs on Spark1 using the rotating state capture from agenerr36. It preserves the indexed verdict and measures states for the next compiler change. Source and verification-tool identity: 14517c03f7bd0d3aed6905a20742fb43dad337e8. The B and guest inputs are retained under /workspaces/kprog-raw/agenerr37/; diagnostic outputs are under /workspaces/kprog-raw/agenerr38/. No production change landed in this session.
