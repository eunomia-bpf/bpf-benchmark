# atrlimit15 result

Completed a control-flow diagnosis of the retained post-BYpc61 and post-JKA8lH
B120363 exploration-limit refusals. No production changes or new B/loads.
Tracee pair 0/2 -> 0/2 retained; five-request group 1/5 -> 1/5 retained.
Other applications untested; no census.

P 0x50d0 -> 0x4c48 is an exit, not an outer-loop backedge. 0x4c48 restores
x27 then branches to 0x322c, with no path back to 0x5018 or 0x50d0 in either
native CFG. C16973 maps to P 0x504c, a separate load path that cannot reach
the copy loop. The refusal path skips its adjacent B dispatch block.

The actual loop is P 0x5018..0x5034, B120223..120286. C16913 offers the
outlined scalar-source copy, but neither retained B contains its function.
The missing compile-time contract conjunct is the next investigation.

Exact next step: create a fresh task worktree; start from the receipt's
post-BYpc61-b-copy-head.txt, post-BYpc61-b-copy-loop.txt,
post-BYpc61-source-map.txt and post-JKA8lH-source-map.txt, plus
kprog/arm64/arm64_sim_local_bpf.h:209-245. Inspect optimized LLVM for the
C16913 contract (bound <=4095, scalar source tag, map-value destination tag)
and simplify its faithful lowering. Generate/load changed B once per pair;
check affected accepted post-1Pr8DN before any gain lands. Census provides
application counts. Preserve atrlimit14/candidate.patch as a separate input.

Raw evidence: /workspaces/kprog-raw/atrlimit15/. Retained B generation tool:
c6db3ef927932077af2c9cbe7b9507c483d222f9. Source-render base:
b24be55200774f3bfff704c79176df4ab20eba54 plus the saved nonalias patch.
Both retained refusals remain the blocker to landing. The task worktree is
dropped after recording the evidence; source-only compiler products removed.
