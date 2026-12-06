xlsframe62 completed the packed-tag correlation step using the xlsframe61 worktree.

Tracee post-LSEu4v: 0 accepted / 1 refused before; 0 accepted / 1 refused after. Two different B loaded once and indexed; no production landing.
Saved commits: 85ca41a3b6 direct-byte packed-tag stores; b9991e0030 private local byte cells; c0bf3d6cf4 full-width scalar discriminator. Worktree saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe61-20261206T054354Z.
Tag1: P0x2b8 tag stays 6 and skips the tag-4 pointer-add branch. First refusal B94915, P0x757, 4,615 processed; rounded chain 512 B.
Tag13: P0x2b8 and P0x757 tag-4 pointer-add branches are skipped. First refusal B121022, MIR bb.23850, P0xcbd, 7,323 processed; rounded chain 512 B. Cause: unbounded scalar plus map pointer. Source semantic rejection was not established.
Both generations are experimental retained-MIR compositions; production gen.py integration remains necessary before landing.

Exact next step: restore saved candidates; trace scalar R1 and pointer R4 into bb.23850 at P0xcbd from tag13/instruction-evidence.json, preserve the source interval invariant, and integrate the measured frame/discriminator layout into production generation. Generate post-LSEu4v only, compare with /workspaces/kprog-raw/xlsframe61/tag13/word-tag.bpf.o, claim and load only a different unindexed B once.
Raw evidence: /workspaces/kprog-raw/xlsframe61/ and tag13/.
Receipt: kprog/results/verify-tasks/xlsframe61/README.md.
No background jobs or pending task claims. Compiler scratch removed.
