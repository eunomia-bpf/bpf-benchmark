xtetlimit186: candidate 85e0ff8bdd measured; affine endpoint lowering remains unfinished. No production landing.

post-13aOPX: one new load, refused B12368 / P0xce4, processed=1129001, physical frame 488 B, rounded chain 512 B.
post-1O5BCt: retained indexed refusal from the same bytecode; zero extra loads.
Both bsame comparisons with xtetlimit184: different executable section. Both native identities unchanged.
Tetragon named cohort 0/14 -> 0/14; representatives 0/2 -> 0/2. Other applications unchanged by this task.

Measured cause: callback pointer/memory effects compose, but State/join/callback-return retain no affine scalar-memory equality. At P0xb55/P0xb70/P0xccb the relevant scalar constants are unknown. The generated capture still computes position + used, then subtracts kept.
Conditional arithmetic evidence: 8,394,753 partition cases; zero arithmetic failures or count-only guard paths under position=base+remaining and remaining in [0,4096]. This establishes the transfer arithmetic under that premise, not the whole-program premise.

Original candidate production commits remain unlanded: 9ab05a37fd, 59480a6835, 660f9c6be3, 440501b4ad, f2bf3bb239, 85e0ff8bdd.
Restored production copies were saved/dropped: 4f8119bf28, 488edc0b1f, c6a2346d4e, c3c78d865e, cd9c10f5c9, 8e0983ddda.
Saved worktree patches: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit186-20261207T141030Z/.
No running jobs. Both task worktrees were removed within their TTL.

Exact next step: restore 85e0ff8bdd in a fresh task worktree; add path-qualified relation position-base-zext32(remaining)=0 and establish its initialization across P0x45b/P0x50f/P0x61f/P0x62b. Transfer it through native count and position updates and callback count-before-guard/publication paths, loop joins, callback returns and overlapping writes. Lower the existing P0xb53 positive-count predecessor through P0xb55/P0xb64 to base+4096-kept; preserve native no-progress values and the original ADD flag operands. Generate the two still-refused representatives, compare with bsame printed words, then claim/load each changed eligible B once. Generate the twelve remaining requests after a representative gains; land on named gains.

Receipt: kprog/results/verify-tasks/xtetlimit186/README.md; raw /workspaces/kprog-raw/xtetlimit186/.
Blocker to the affine rewrite: the required qualified whole-program relation is not represented or proved by current analysis. No external blocker.
