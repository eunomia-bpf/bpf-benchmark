xtetlimit72: complemented Boolean-fold representation

Restoration 1208afe2be retains measured candidate 54198bc82b in the task worktree. Candidate 9bf06ba4e8 changes the packed Boolean fold: bit 1 retains AND mode, and bit 0 holds result XOR mode. Publications use a shift, XOR and OR; final loads decode the result, and the source zero-result call retains its value. The recognized source lifetime and native stores remain as before. The semantic check passes on 590,496 transitions across 78,728 publication/reset sequences and eight native mode values.

The requested single diagnostic of B at 54198bc82b records 834,623 instruction visits across 1,373 instruction indices. B37904 has 1,296 visits. Before mode extraction, the packed value is 0..1 in OR mode and 2..3 in AND mode. B37900 records R2=0 on 863 visits and R2=1 on 433 visits. B37904 records R8=0 on 862 post-instruction states and R8=2 on 433; its terminal visit has no post-instruction state. With register identifiers normalized, B37895 has one recorded state, B37899 has two, B37903 has one, and B37904 has two.

P0x21d7 compares the mode with 6, and P0x21dd-P0x21ec initialize the four source result slots in AND mode. P0x22e5-P0x2306 produces the Boolean value that P0x230a stores from ESI into rsp+0x48. B37904 is the mode-preserving AND 2 in the publication update following that store. This is the measured mode/result packing addressed by the candidate. The diagnostic records 16,777,217 processed instructions and a 504-byte frame. Its log is compressed at /workspaces/kprog-raw/xtetlimit72/diagnostic/full-state.log.gz (95,356,525 bytes); diagnostic-receipt.json records its hash. The indexed refusal of B at 54198bc82b remains recorded.

Generation completed at 9bf06ba4e8. bsame.py reports different. The new B has 68,542 instructions versus 68,521 and retains 13,940 conditional jumps. Its frame is 512 bytes, rounded to 512. vindex claim returned reserved, and exactly one ordinary load was added as refused: B36454 after 16,777,217 processed instructions. The verification commit and file hashes are in verify-identity.json. Tetragon accepted 0/14 -> 0/14 and refused 14/14 -> 14/14 for the named shared-B group. Both indexed B refusals are retained.

The new stop B36454 is a 32-bit left shift by 2 in x86_shift_result.h:11, following B36453's fp-376 reload. B36451 maps to the P0x2373 result branch. new-stop-evidence.json retains instruction bytes and the surrounding source locations. The new B has no diagnostic capture.

There is no acceptance gain, so the production candidate is saved without landing. All generation, load and analysis jobs have finished. Compiler scratch is absent, and raw outputs remain at /workspaces/kprog-raw/xtetlimit72. Diagnostic and generated-object evidence archives accompany this receipt.

Exact next step: restore 9bf06ba4e8, retaining complemented Boolean folding, the paired condition-byte lowering and the word-alignment shift pair. Resolve the source of fp-376 and the interval states at B36454; the one diagnostic capture of this newly indexed B is available. Keep its refusal and do not ordinarily reload either retained B. The landing blocker is the named group's processing-limit refusal.

Worktree records: 4ad0a2911a Record Boolean-fold state evidence and candidate refusal; a0914fda1d Retain diagnostic and generated-program evidence archives.
Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit72-20261206T062416Z. Worktree removal completed.
