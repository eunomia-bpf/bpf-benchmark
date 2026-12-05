Completed the measured-cause stop condition for post-BZEDvA; no production change landed.

Retained candidate: 1d6e1491c4 — Preserve arm64 scalar tag identity in full-width frame spills (unlanded).
Tetragon: named request 0/1 -> 0/1; inherited cohort 0/16 -> 0/16. Other applications untouched. No generation or loads this task.
B537039 CALL -1 is the existing SP-alignment fault arm for linked P offset 0x450, stp x19,x0,[sp].
The closed 40-value incoming-SP IR graph is 16-byte aligned (-112 leaves; additions divisible by 16).
Experimental scalar mapping moves original spill 457/storage 520/component 200467 to map offset 8; reload loses known alignment bits and reaches the fault arm.
Reproducible diagnosis and hashes: kprog/results/verify-tasks/atetframe42/diagnose.py and instruction-evidence.json.

Exact next step: seed scalar-provenance retention from the AND_ri 15 SP-alignment predicates, preserve the full SP dependency closure in physical full-width frame spills, leave the alignment fault arm intact, and measure the resulting frame/call chain. Generate only post-BZEDvA from a fresh task worktree, bsame against retained atetframe40 B, claim/load each changed newly reserved B once. Integrate external frame stages after a gain, compare integrated B, then land.

Task worktree saved/dropped: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe42-20261205T211726Z.
No background jobs or external blockers. Raw evidence: /workspaces/kprog-raw/atetframe42.
