# Next step

Continue from saved candidate 5062f372a3032decb8469d3f4abb37c5b75740de and candidate.patch. No acceptance gain was recorded, so the arange14 worktree is dropped with its commits saved. Cohort counts remain Tetragon 0/31 and Tracee 2/13.

The next step is semantics-preserving checker-state reduction at the byte-copy paths now reached: post-DVhNxO B34402 maps to P 0x1e60, ldrb w10, [x9, #136]!; post-DtnFwf B6176 maps to P 0x2f2c, ldrb w10, [x2, x9]. Both stop at 16,777,217 processed instructions. Start with mapping.json, instruction-evidence.json, records-v5.json, verifier-summary5.tsv, candidate.patch, and kprog/verifier_shaping.py Arm64RangeProvenance. The copy-tail and pointer cohorts remain in programs.tsv with their retained evidence.

Each of the four newly observed B has its own durable index verdict. Compare any new B against the latest retained object and obtain a claim before its first load. Keep post-BCcnzN and post-j1Jnx6 accepted without regeneration or reload.

Generation and both Spark verification batches finished. No task generation, load process or guest remains. No P-side semantic refusal was proved; the remaining causes stay open.

Saved commits: /workspaces/kprog-raw/worktrees-saved/kprog-arange14-20261204T084627Z/. The arange14 worktree was removed after saving.
