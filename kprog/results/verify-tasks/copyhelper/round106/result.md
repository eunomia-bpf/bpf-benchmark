Copy/fill spill lifetime, round 106

Candidate generation and verification source: 5852c0ae4dc7c0cabb629d907c7d3edba7624c07. Production candidate 8c701e32261ef7bb99fa036d79812d9f448fb73a removed ten dead private spill identity pairs; its eight liveness tests passed in round105. This round completes its measurements and makes no production changes.

Both named x86 Tetragon requests generated successfully. bsame.py compared each with its retained copyhelper103 object and reported different executable sections and relocations. Both candidate objects have the same indexed B digest, 1c093c1635cd818ca8c3cc79d37b26eb1a8dc31d187cf43a5754f7ad89083e62, and a 520-byte frame. post-fg2gAp reserved its index key, received one first load and was indexed refused at 2026-12-06T03:02:19Z. post-vGBOlO reused that indexed refusal without another load. Claim exits were reserved (1) and retained (0), respectively. Each verdict remains with its B and source commit.

The first refusal is B364 after 328 processed instructions: an eight-byte R3 spill at fp-520, with checker stack summary 512. Candidate executable bytes confirm opcode 0x7b, register byte 0x3a, offset -520. Candidate DWARF maps B363 to C325 / P 0x176, B364 to line 0, and B365 to C329 / P 0x17c. This is a compiler spill between the conditional branch and the following source load. instruction-evidence.json records the current mapping and the historical original cell 327 / packed cell 345 / final cell 64 correspondence.

Counts before -> after, retained receipt counts with no census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

No named request gained, so the candidate was saved and dropped rather than landed. Saved chain: 840ed48215, a488977b81, 3efe1c878d, 8c701e3226, 5852c0ae4d. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper105-20261206T030514Z. The copyhelper105 task worktree was removed at 03:05Z, within its TTL. Five compressed machine IR records were retained under /workspaces/kprog-raw/copyhelper106/machine-ir/ before deleting /var/tmp/kprog-tmp/copyhelper105. Generated B, request contexts, comparisons, index records and logs remain under /workspaces/kprog-raw/copyhelper105/. Raw summaries for this round are under /workspaces/kprog-raw/copyhelper106/.

Exact next step: restore the saved candidate chain in a new task worktree and trace the R6 consumers after the two remaining full-width cell327 reloads in bb.3803 and bb.10805, using the retained candidate.mir.gz and remaining-read-contexts.json. Measure whether their live range can be shortened while preserving the original volatile input value and source semantics. The measured blocker is the 520-byte frame and B364 spill; no candidate change landed. No background jobs remain.
