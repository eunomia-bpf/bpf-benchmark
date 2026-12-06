Completed xpair8 by recovering xpair7's finished first-load verdict and recording the measured cause.
Unlanded candidates: 102673daef frame reuse; c7415d982e defining-store lifetimes; 18f111e35f SSA lifetimes; 2b3623536f guarded u32 sums; 17e1c774b0 capped non-wrapping sums.
Tracee named accepted: 0/2 -> 0/2. Recorded x86 census: 299/385 unchanged; no census ran.
post-8wjan3 B at 17e1c774b0 refused at B51326 after 28096 processed, frame 400 B, mapped to destination P0x2194, not source read P0x2190. Cursor [1,32000] is retained; reported access offset 32529 plus 8 exceeds value size 32536. Copy-loop index is 392 on that path.
Native count reaching definitions are fully traced, deriving [1,110] at P0x166f/P0x215f. Subset checks: 192000 identities, 11 boundaries, six negative cases passed. xpair7 performed one generation, one bsame comparison and one indexed changed-B load; xpair8 performed zero generations and zero loads. post-jFjsww retained its refusal with no regeneration or reload.
No gain, so candidates saved and worktree removed: /workspaces/kprog-raw/worktrees-saved/kprog-xpair7-20261206T233852Z/.
Next: restore these candidates on current master, carry native count [1,110] through the affine guard and copy-loop SSA merge at P0x2194; generate only post-8wjan3, compare with xpair7 retained B, and load a changed B once.
Blocker: copy-loop count interval is not retained by the checker; cursor cap is retained.
No background jobs or pending claims. Raw records: /workspaces/kprog-raw/xpair7/. Receipt: kprog/results/verify-tasks/xpair7/.
