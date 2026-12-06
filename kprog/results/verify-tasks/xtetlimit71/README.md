xtetlimit71: unsigned word alignment interval lowering

Restoration efdf3f91f9 retains the eight production paths from candidate 91a5e320ce. Candidate 54198bc82b adds 19 production lines for 32-bit immediate AND 0xfffffffc. The helper uses two unsigned shifts and the existing ALU flag calculation. The frame and the indexed verdict are checked on the regenerated B.

The one diagnostic of B at 91a5e320ce contains 759,705 instruction visits across 3,644 instruction indices. B36531 has 1,127 visits and 124 normalized state records. The P0x223c unsigned bound remains at B36533; its fallthrough B36534 has 138 visits and 11 normalized state records. The slot fp-344 is written at B36077 by P0x21f1 (LEA r15d, [r10+12]). B36534 retains positive lower bounds, including 132..1000 and 72..1000. B36536 (P0x2241 AND edx, 0xfffffffc) maps these to 0..1000 with the low two bits clear; 137 recorded results have the same normalized state.

B38343..B38350, the folded result loads in the P0x2349 region, each have 2,217 visits. B38351 maps to the source branch at P0x2361. Their source and instruction bytes are retained in spill-source-evidence.json. The capture is diagnostic evidence; the indexed processing-limit refusal at 91a5e320ce remains recorded.

The compressed capture stays at /workspaces/kprog-raw/xtetlimit71/diagnostic/full-state.log.gz (91,021,930 bytes); diagnostic-receipt.json records its hash. The instruction evidence, runner and analysis scripts are retained in diagnostic-evidence.tar.gz. Unit inputs cover 76,592 unsigned values and 10,004 intervals against the emitted shift instructions.

Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14. B at 91a5e320ce remains indexed refused. The changed B at 54198bc82b was compared with bsame.py (different), claimed reserved once, loaded once and indexed refused at B37904 after 16,777,217 processed. Its frame is 504 bytes, rounded to 512. The new stop is AND immediate 2 in the Boolean fold update after P0x230a. Verification source and file hashes are in verify-identity.json.

The new B has five right/left shift pairs; the P0x2241 pair is at B36537-B36538. Executable instruction counts are 68,516 -> 68,521 and conditional jump counts are 13,940 -> 13,940. The emitted arithmetic unit check passes on 76,592 values and 10,004 intervals.

An initial generation was stopped after the test receipt assembly failed before the candidate commit. Its log and process record remain retained; it produced no load. The completed generation identifies candidate 54198bc82b.

The candidate has no acceptance gain and is saved without landing. No background jobs remain. Compiler scratch is removed after records are committed. All run outputs remain at /workspaces/kprog-raw/xtetlimit71.

Exact next step: restore 54198bc82b, retaining the earlier paired SETE/SETNE lowering. The new B has no diagnostic capture. Inspect the Boolean-fold mode/result state at B37904 (AND 2) after P0x230a; take its one diagnostic if the incoming differences are needed. Keep both indexed refusals and do not regenerate or ordinarily load either retained B. The blocker to landing is the processing-limit refusal of the named group.

Final worktree record: 77d174723c. Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit71-20261206T061015Z. Worktree removal completed.
