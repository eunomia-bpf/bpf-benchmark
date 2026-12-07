Candidate saved; no production landing.
4dc9aadfd5 — Preserve taken affine interval guards in x86 lowering (283 additions, 18 deletions across five files, including the restored lowering chain).
Native P0x1ffe establishes EBP 1..110; P0x21bb transfers that interval into the helper length at P0x21c0.
Focused checks: 19,275,492 arithmetic comparisons and six negative recognition cases passed.
post-8wjan3: generated in 88.4 s; bsame different; claim reserved; one load refused at B112438 after 29,290 processed; frame 384 B. Verdict indexed successfully.
B at 5c44e93251 remains refused at B38010/P0x21c0 after 15,410 processed, frame 384 B.
B at 4dc9aadfd5 is refused at B112438/P0x2204, the native byte read from RBX+RAX. The checker records task_info_map value size 200, base offset 152, copy offset 48, and a one-byte read at offset 200.
Tracee named: 0/2 -> 0/2; generated request: 0/1 -> 0/1. Recorded x86 census 299/385 unchanged; no census run.
Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-xpair14-20261207T011134Z.
Worktree removed; 200,067,683 bytes of compiler intermediates removed after retaining compiler records. Raw objects and logs remain under /workspaces/kprog-raw/xpair14/.
No background jobs or pending claims.
Next: Restore 4dc9aadfd5 in a fresh task worktree on current master. At native P0x2204 trace RBX map-pointer provenance and EBP copy-length correlation along every predecessor; establish whether P constrains the read to the remaining 48 bytes. Preserve a proved native interval, or record the native semantic refusal. Generate only post-8wjan3, compare against its retained B from xpair14, claim, and load a different B once. Land when the named request gains.
Blocker: map-value byte read at B112438/native P0x2204. Native reachability and the source-pointer/length relation remain the next task.
