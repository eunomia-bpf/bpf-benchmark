xtetlimit193 completed the predecessor generation/comparison and measured the first pending-publication loss. No production landing.

Saved candidates: b76035c10b (prerequisites), b180147230 (affine publication snapshots), 2de417e67d (immediate widths).
Both representatives generated at 2de417e67d and compare same to retained B; zero new loads/claims. Rounded chain 480 bytes each. Retained refusal at 5e05f2732a: B12839/P0xdc9, processed 2368975, cursor -7..4102 / value 4352 bytes.
Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2. Other applications not evaluated. Tests: 17 domain + 6 publication passed.
Relation count: P0x75a 16; P0x78c, P0x792, P0xb53, P0xb55, P0xccb zero in both analysis modes.
Measured cause: P0x9d1 initially creates two pending relations. P0x9f0 indexed byte store calls x86_exact_cells.transfer -> forget_memory(), clearing both; P0x9f5 intersects the empty pending state and P0x792 loses the loop invariant.

Worktree xtetlimit192 saved/dropped; patches at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit192-20261207T163534Z/. Compiler scratch removed, persistent evidence kept. Both diagnostic processes exited 0; no background jobs remain.
Exact next step: restore saved candidates in a fresh task worktree; implement native bounds/root-aware indexed-store effect transfer at P0x9f0, preserving only relations whose cells are disjoint from the possible write. Continue through indexed copies, pointer publications, helper/callback effects and joins to positive-count P0xccb. Generate the two still-refused representatives, compare, claim/load/add each changed eligible B once; after representative gain generate remaining twelve and land on named gains.
Blocker: unfinished indexed-store and publication/loop transfer. No external blocker.
