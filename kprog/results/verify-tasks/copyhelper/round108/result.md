Copy/fill frame measurement, round 108

The copyhelper107 continuation completed successfully before this task read its results: generation.exit=0, pipeline.exit=0. Both named requests were generated at ccd11b241ed56b12bc98f69ec2935882d81ae974 with a clean recorded source diff and source-content digest 4c0a97419e0262a8f9df7e28fdf761aab028db2ec0b08c38b064a6c2caff5b73. Each generated object has a 512-byte kprobe/trusted frame. Its .text helper frame is zero.

The retained B at 5852c0ae4d remains refused: measured frame 520 bytes, first refusal B364, 328 instructions processed. Each newly generated B at ccd11b241e differs from that retained B by bsame.py. The new objects share B digest e08cd01f72c80df33aae46e79f9b2eabd6d9daa38831cfd917e58ce4e2a43f6c. post-fg2gAp reserved its index key and received one load, refused at 16,777,217 processed instructions. post-vGBOlO reused that retained indexed refusal, with zero additional loads. Index key: 86c7bd67cac3a1154c3a56cb224df7ddc8f301c26d6f5ab90f3163fb7819bd5c. The generation and verification-tool source commit for this completed run is ccd11b241e. No programs were regenerated or loaded in round 108.

Measured current cause: processing limit, last logged instruction B103308, r0 <<= 32, encoded 6700000020000000. The preceding DWARF row B103300 maps to generated C line 13490, P 0x44d1, the 64-bit RAX store to [RSP]. The checker reports a 512-byte frame. instruction-evidence.json records the exact checker lines and source mapping. A state-frequency histogram has not been measured for this B.

The earlier 520-byte probe and the completed generation have different MIR inputs. The earlier input has 203,744 blocks and 69 frame declarations; the completed generation input has 49,394 blocks and 75 declarations. mir-inputs.json records both text hashes and paths. The completed generation's lowering record has 13 split spill webs, six constant-region reconstructions and six affine reconstructions. Its frame has reached the requested 512 bytes. No causal claim equates the distinct MIR inputs.

Restored the six candidate commits in a task worktree at master a09cb2f8a3: 49c7945aa5, 4a8546dbe1, 337afe3a4e, 2df4e42d83, e97bd8aa94, 42a23abf93. No new production change was made and no candidate landed, because the named requests have no acceptance gain. wt.sh drop saved these commits under /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper108-20261206T032639Z and removed the worktree at 03:26 UTC.

Counts before -> after, retained receipt counts without a census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Supplemental graph extraction completed with exit 0 on the earlier retained MIR: 183 eligible cells, 65 colors, and a measured pairwise interference clique of 65 eight-byte cells (520 bytes). clique-members.tsv lists every member. clique-summary.json classifies local defining instructions as constants, frame/global addresses, private-cell reloads, arithmetic, memory loads or unresolved incoming register values, with examples per cell. These reused storage cells contain several logical values. The five-line instruction neighborhoods do not prove complete reaching roots, arithmetic dependencies or memory immutability; unresolved origins remain explicit. Full access evidence is retained compressed at /workspaces/kprog-raw/copyhelper108/clique-evidence.json.gz. Graph processes have exited. No round-108 background jobs remain.

Exact next step: the request generation has reached 512 bytes, and the live request problem is the processing limit of B at ccd11b241e. Use the documented x86 full-buffer state capture once on that indexed B, retain it as a diagnostic next to its existing verdict, and rank the instruction-state histogram before choosing the next semantics-preserving compiler change. Existing indexed B receive no further acceptance load. Preserve both the earlier frame refusal and the new processing-limit refusal.
