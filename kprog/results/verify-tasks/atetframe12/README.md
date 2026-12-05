# Arm64 Tetragon release-offset frame result

The named cohort retains 0/16 accepted before and 0/16 after. The existing sixteen refusals remain in programs.tsv with their original source commits and logs. No new checker load or verdict was recorded.

Generation completed for candidate a8f239463fdf1cd4c673aa5d6aff7be9a436ffae. Both post-BZEDvA and post-JJoagQ use 704 B. The preceding e6c3491281 candidate measured 696 B for each; master representatives measured 800 B in the preceding receipt. These are offline frame measurements, not new checker verdicts. bsame.py reports different executable artifacts for both relative to atetframe10/storage. Candidate objects remain under /workspaces/kprog-raw/atetframe11/offset/gen/; frames.json records hashes, comparisons and slot evidence.

Each frame contains 65 eight-byte spill slots and 184 B in other stack objects: 704 B total. Each has 24 slots below -512. The deepest slot is 499 for post-JJoagQ and 504 for post-BZEDvA. Their reaching definitions are source-SP-derived values plus 151 and plus 47. The +151 definition comes from native PC 0x297c / 0x29bc (add sp, sp, #0x30); the +47 definition comes from PC 0x14b8 / 0x1508 (ldr x30, [sp], #48). The release-offset materialization adds 8 B relative to the preceding candidate and is not retained for landing.

The frame-cause completion alternative is satisfied. No production change lands. The atetframe11 worktree is saved and removed with wt.sh drop. The measured smaller e6c3491281 candidate and the 704 B candidate remain available as patches and retained bytecode. No performance run was made. See result.md for the exact next step.
