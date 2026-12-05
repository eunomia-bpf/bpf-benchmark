Task xlimit26: Tracee post-g3rXmG, before 0 accepted / 1 refused; after 0 accepted / 1 retained refused. Other applications: zero generation and zero loads. Application totals remain with the coordinator census.

The existing B at 3b159e0cf1 remains refused at B94452 after 16,777,217 processed instructions. The xlimit25 diagnostic recorded 707,738 visits across 660 instructions; B94123 has 12,281 visits and B93888 has 8,448, mapped to the packed byte-copy result at verifier_shaping.h:72. prior-diagnostic-summary.json preserves that evidence. This receipt performs zero reloads.

Next step: adapt 3d1d8395d7 and cfa4299636 to the inlined helper in worktree /var/tmp/kprog-worktrees/kprog-xlimit23, validate byte-copy semantics, generate post-g3rXmG, compare with the retained B, and claim/load only a different unindexed B. Land using task name xlimit23 when the request gains.
