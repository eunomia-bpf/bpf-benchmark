Production: no new production commit and no landing; the named representatives remain refused.
Unlanded predecessor commits saved/dropped:
- 88847f484f Retain capped cursor candidate for count interval continuation.
- 90dd5f38f0 Retain register-written scalar subwords in stack value cells.
- 48db5d7fa7 Preserve narrow stack values across disjoint writes.

Tetragon before/after: 0/14 -> 0/14. Representatives: 0/2 -> 0/2. Other applications outside scope.
B at 48db5d7fa7 refused: 7,241,861 processed, B16896 / P0xce4, frame 496 B.
Earlier: a1e1e6c7a2 refused after 11,508,992 at B12528 / P0xce4; ee04bcff35 refused after 7,462,611 at B12339 / P0xce4.
Both bsame comparisons were different. post-1O5BCt retained its predecessor first-load refusal; post-13aOPX reused that matching indexed refusal via read-only lookup. This session: zero generation, claim and load calls.
Measured cause: B2292 saves count at frame -152, P0x62f/B2336 writes offset 124, P0xb3d/B11250 retrieves the saved U32 count: the adjacent flag write now leaves the cache intact. Its input was already uint32 [0,0xffffffff] at P0x62b/B2290, originating from process_call_heap+25616 at B2282 (consumed by P0x624/B2283). Earlier P0x45b/B970 initialized that field to 4096.
Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit155-20261207T050355Z. Worktree removed; scratch removed; logs and B objects retained.
Exact next step: trace field writes, helper effects and aliases between P0x45b and P0x624; preserve only a source-established field/cursor relation, then regenerate the two still-refused representatives, compare retained B and claim/load each changed B once. No constant cap or unproved range assumption.
No background PIDs. No external blockers. Receipt: kprog/results/verify-tasks/xtetlimit156/README.md.
