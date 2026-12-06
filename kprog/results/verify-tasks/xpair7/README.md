# Paired x86 cursor continuation

Continued xpair7 in xpair8 on 2026-12-06. The named Tracee requests remain 0/2 accepted before and after; the recorded x86 census remains 299/385. This continuation ran no census, generation or load.

The candidate at 17e1c774b0a9056140aba12873d716bb2e6ed715 generated post-8wjan3, compared different from xpair5, and received one indexed refusal on 2026-12-06T23:28:15Z. Source hashes match that candidate. Verification identity and load-source commit b401ebd5a59d1277a74ceaf2e175d9912cc43df7 are retained in verification-identity.json. post-jFjsww keeps its recorded refusal with zero regeneration and zero reload.

The earlier B at 59bd066eb2 was refused at B44022 after 4517 processed instructions with a 392-byte frame. B at 17e1c774b0 was refused at B51326 after 28096 processed instructions with a 400-byte frame. Its capped destination cursor remains [1,32000]. The first refusal maps to native destination store P0x2194; it is not the native source read P0x2190. The checker reports an 8-byte access at offset 32529 in a 32536-byte map value. Its loop index is 392 on this path. These are separate retained verdicts.

Every reaching count definition was traced: P0x166f receives the table load P0x14fd or constants 110 at P0x1643, 16 at P0x151e and 28 at P0x1612 through P0x1649. P0x215f receives the table load P0x1fed or constants 110 at P0x2133, 16 at P0x200e and 28 at P0x2102 through P0x2139. Native branch edges derive count [1,110] and cursor [1,32000] at both sums. The count table path uses the exact modular affine guard; the sum cannot wrap in these intervals. The candidate retains the capped cursor SSA value across the wide equivalent sum and original branch. Other paths retain modular arithmetic.

Subset checks passed 192000 sum/branch identities, 11 affine boundary cases and six negative cases. The continuation checked candidate source identity and read the indexed verdict without another load. Raw artifacts remain under /workspaces/kprog-raw/xpair7/.

No acceptance gain: the five production candidates remain unlanded and the task worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-xpair7-20261206T233852Z/. Candidate commits: 102673daef (frame lifetime reuse), c7415d982e (defining-store lifetimes), 18f111e35f (SSA lifetimes), 2b3623536f (guarded u32 sums), 17e1c774b0 (capped non-wrapping sums). Each production commit names the faithful specialization sentence in kprog/docs/design.md. No background jobs or pending claims remain.

Next: restore the saved candidates in a new task worktree on current master, preserve the derived count [1,110] across the affine guard and the P0x2194 copy-loop SSA merge, and keep native semantics. Generate only post-8wjan3, compare against xpair7's indexed B, and load a changed B once. The measured remaining blocker is the copy-loop interval; the cursor cap is retained. Genuine semantic declines stay declined.
