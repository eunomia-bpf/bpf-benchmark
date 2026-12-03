Production commits: none; bounded-copy draft saved, worktree dropped.
Tetragon named scope: 1/2 retained accepted -> 1/2 retained accepted.
post-Z9ztjU: refused -> retained refused (B3939, processed 16777217).
post-EeZd6b: accepted -> retained accepted (processed 3538959).
8 B generations (four revisions), 0 new loads, 0 timing runs.
Verification-tool generation commit: c6db3ef927932077af2c9cbe7b9507c483d222f9.

Exact next step: preserve the map-value pointer type through 64-bit CINC
at P0x554, with the same conditional increment and flags; then regenerate
post-Z9ztjU and post-EeZd6b and load each changed B once.
Start from kprog/results/verify-tasks/azcopy2/{README.md,candidate.patch,
cinc-provenance.txt,post-Z9ztjU-p-preheader.txt,emitted-copy.txt,requests.tsv}.
Current CINC opcode 29 takes the scalar write path, so the candidate's
map-value destination dispatch is eliminated. Candidate4's function table
contains no copy function. No P-side defect has been established.
The production acceptance condition remains open.
Raw outputs: /workspaces/kprog-raw/azcopy2/.
Saved patch: /workspaces/kprog-raw/worktrees-saved/kprog-azcopy2-20261203T063723Z/uncommitted.patch.
No running task process or guest remains; task worktree removed.
