Arm64 source-region optimization, arange167

Candidate 9dbf5f49e3 selects MemorySSA-based value numbering after region inlining. The complete O2 semantic fixture passes 4096 comparisons and preserves BTF, one entry and one stack map. Restored candidate commits are d49293c65a and d3fa85d3f3.

At bb1f98051c, post-3JT6pR and post-7d0EC6 each reached the 7200.1-second generation timeout; post-fSeJSO ended with MemoryError; post-pzCbRM ended with FileExistsError. No stock-checker load followed those generation errors. Ordered MIR contains a1536-byte boundary object; final frame layout was not reached. Pass-manager intervals and generation errors are retained in the accompanying evidence files.

Named Tetragon requests:0/4 before and0/4 so far. Supplied cohort counts remain Tetragon0/17, Tracee1/6, arm64264/349. Candidate generation is active. result.md gives the PIDs, worktree deadline and exact continuation. Each changed B is compared with retained B and receives one indexed first load using verification source9dbf5f49e3.
