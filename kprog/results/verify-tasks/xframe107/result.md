Production changes: none. The measured-cause endpoint is complete; corrected analysis and mapped instruction evidence use the existing xframe106 capture. No regeneration, ordinary loads or recapture.

post-0s9h2j at 1dfb826b88: indexed refused verdict retained, 16,777,217 processed, B159811; 674,285 slots, frame 496+0 B, rounded chain 512 B. Capture: 346,739 instruction visits, 2,530 locations. The [RSP+4] 32-bit stack-store range B159804..B160039 accounts for 124,677 visits; B159804 has 5,415 visits. Parent snapshots at B159811 retain the same frame and dispatch values while fp-344 has 1,024 distinct values. Analysis now reads standalone and parent states as well as inline states.

Counts unchanged: Tetragon named 0/33, application 68/116; Tracee named 0/19, application 132/165. No census run. Saved restored chain head 4d367764a7 remains available; no worktree created or source landed.

Exact next step: restore the 23-commit saved chain named in xframe106/restored-commits.txt into a new task worktree, specialize the statically known [RSP+4] partial-store lowering while preserving byte contents, pointer representation and live values, then generate under 6 GiB, compare, claim/load changed B once and land on named gain. Limits: slots <1,048,576 and rounded chain <=512 B.

No background jobs remain. No external blockers. Raw analysis /workspaces/kprog-raw/xframe107/; retained capture /workspaces/kprog-raw/xframe106/diagnostic/full-state.log.gz.
