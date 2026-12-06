# xtetlimit68: second Boolean reduction lowering

Tetragon named group accepted 0/14 before and 0/14 after; refused 14/14. B generated at 299a72e667 differs from the retained B and was refused once at B36680, with 16,777,217 processed instructions. Its frame is 504 bytes, rounded to 512. The verdict claim was reserved, followed by one load and a durable add. Guest verification source: ce03d1dc984652c0cade5beeb7ecbb5248bb3998. Earlier B at 9f281725ed keeps its indexed refusal at B37237 / P0x2359. There was no repeated capture or ordinary load of that B.

The completed xtetlimit67 capture records 238 scalar identities in the packed-lane load preceding B37237; its final shift yields 0, 1, or [0,1]. The tag mask has two recorded values. The initializer, four publications, bounded zero fill and final reduction sources are recorded in instruction-evidence.json and proof.md.

Candidate 299a72e667 restores the retained lowering stack and extends its guarded fold to four fixed, ordered Boolean publications and a disjoint 4..16-byte zero-fill path. The original native stores, helper operations and logical reduction remain. The first lifetime passes 13 changed-premise cases; the second passes 15 changed-premise cases and 70 algebra cases. Rendering against the same restored renderer with folds disabled changes exactly 16 intended blocks and preserves 2731 blocks. The extension emits a second accumulator initialization, four publication updates, a fill result update and four final read replacements.

The new refusal B36680 is in x86_sim_bpf_zero_flag, at x86_sim_local_bpf.h line 1073. Its generated source coordinates map the equality operands to P0x2264 (cmp esi,edx), immediately before the first fixed publication. new-instruction-evidence.json retains the B bytes, source records and checker instruction; new-source-map.json names the native operation. No diagnostic of this new B was run.

The named group did not gain. The candidate stack and receipts are saved by wt.sh drop, and the task worktree is removed. Raw output remains under /workspaces/kprog-raw/xtetlimit68/. Generation scratch is removed after use. No background job remains.

Exact next step: restore the saved candidate in a new task worktree and inspect B36680's zero-flag lowering for P0x2264. Use the retained ordinary log and source mapping; if differing state counts are needed, run this new B's single diagnostic before selecting a source-equivalent flag representation. Keep its indexed refusal and do not regenerate or reload it merely to confirm the result.

Saved stack: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit68-20261206T052449Z. Production candidate 299a72e667 and record candidate 04b6ab9adb are retained there and in the shared object store.
