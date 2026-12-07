xframe161 result

B at 30582e4bc42bdf565c7f7102ebd3d0ad265189cc for post-0s9h2j differs
from retained B at 62a26f3d4a by bsame.py. Its first ordinary stock-checker
load is refused at the processing limit: 16,777,217 processed, terminal
B329015. The frame is 472+0 bytes; rounded chain 480 bytes; 336,547 slots.
vindex claim exit 1 reserved this B; one load and a durable refused add
completed. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.
The earlier B keeps its own refusal. No other request was generated or loaded.

The diagnostic launch first ended before the checker started because the
guest cannot see the container-layer worktree. Its exit-2 logs remain in
diagnostic-preload-failure. The corrected capture uses shared verify_guest.py
whose SHA256 equals the first load's version. It is the sole diagnostic
checker load for this changed B; its result is separate from the index.

No named request gained, so no production change landed. The inherited
xframe160 worktree was saved and dropped at 2026-12-07T01:36:39Z. Commits
6d9525e5fd (saved-cell lowering) and 30582e4bc4 (dead POP spills) remain
in the object store and /workspaces/kprog-raw/worktrees-saved/
kprog-xframe160-20261207T013639Z. No task worktree remains.

Before: 4,673 reconstructed incoming observations and 2,346 alpha states
at each old POP target B328545/B328580. Current POP annotations begin at
B329225/B329274; the preceding zero stores include fp-344/fp-352/fp-384.
Live Boolean results remain unchanged by the candidate's liveness rule.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

The diagnostic and incoming-state analysis finished. Its terminal counters
also record 16,777,217 processed, B329015 and 472+0 frame bytes. The driver
exited 2; the full-state log contains the terminal counters even though the
small copied verifier log ends mid-state. No further load was performed.
See summary.json, loop-head-evidence.json, incoming-state-evidence.json
and target-mappings.json. Natural-loop visit totals include nested loops.

POP-entry visits before -> after: B328545 88,681 -> B329225 5,962;
B328580 88,679 -> B329274 3,454. The retained current full-state log has
no instruction annotations at either POP entry: distinct incoming-state
counts there are unavailable. No zero-state conclusion is drawn.

The enclosing natural loop B543 (nearest P0x116) accounts for 16,687,008
body visits and five header visits. Smaller heads B52933 (copy iterator
near P0x1444) and B52752 (copy iterator near P0x13f4) account for 59,646
and 59,054 body visits, with 2,046 and 1,553 header visits respectively.
The hottest source group with a nonzero line is line 5797's stack-SP
branch: 2,417,010 attributed visits. Its leading B329160/B329161 have
142,282 visits each. The first refusal B329015 has line-zero BTF; the
nearest preceding nonzero source is the P0x1553 call group, not an exact
instruction attribution.

B52752 has 76 reconstructed incoming observations, 76 alpha states,
19 numeric value-shape variants in R3/R9/fp-264/fp-336/fp-344/fp-352/
fp-416, and 38 variants in fp-392. R3 carries the string-map pointer
interval; fp-344/fp-352/fp-416 carry matching offset intervals, such as
384..391 and 392..399. These are observed differences, not dead values.
B51637 (nearest P0x1308) has 18 reconstructed observations and 18 alpha
states, differing in offset and remaining-count intervals. The leading
B543 and B52933 heads have no retained incoming annotations.

Exact next step: recover 6d9525e5fd and 30582e4bc4 in a fresh task
worktree. Map B52752's copy-loop pointer, offset, and remaining-count
spills to P0x13eb..13f4 and prove their live-byte/interval relationships
through the loop header before changing its lowering. Do not infer
deadness from matching abstract intervals. Preserve every live P value
and the <=512-byte rounded chain. Then generate only refused named
requests; bsame, claim and load each changed B once; land on a named gain.
The technical limit is missing incoming-state coverage at B543/B52933
and both POP entries, and an unproved P-to-spill relationship at B52752.
No infrastructure blocker or background job remains.
