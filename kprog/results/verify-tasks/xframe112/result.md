Commits:
6cdc9f8f0dfa9efa24ebfcea677981d3c4cab520 Record return-slot candidate verdict and interval-definition evidence (results only, 34 files).
Retained candidate d73f0bc4c7 Specialize native returns at proved stack origins (39 production lines, 109 test lines, 2 freeze-record lines); saved, not landed.
Candidate post-0s9h2j: 664,499 -> 468,615 slots; rounded chain 480 -> 480 B. Original run: bsame different; one reserved/indexed load; refused at B440795 after 157,241 processed. Four return tests and seven partial-store tests passed.
This continuation: zero generations, zero loads, zero captures; read-only index lookup confirms retained refusal.
Counts before -> after: Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116; Tracee named 0/19 -> 0/19, application 132/165 -> 132/165.
Branch trace: B152580 full-entry R2 has one normalized interval, R3 3,136 classes. Corrected long-jump traversal shows R3 overwritten before read; fp-336 remains live to B158232, and fp-304/fp-368 also have later reads.
Current refusal evidence: B380582 loads fp-160 into R8=669 (0x29d); B380660 tests 758 (0x2f6), then reaches B440795. Earlier B6602 stores 669 at the call to P0x54f. Native return facts associate P0x84e with 0x29d and P0x8d6/P0x931 with 0x2f6.
Chain saved and worktree dropped: /workspaces/kprog-raw/worktrees-saved/kprog-xframe112-20261206T124515Z. Raw evidence: /workspaces/kprog-raw/xframe112/. Receipt: kprog/results/verify-tasks/xframe112/README.md.
Exact next step: restore the saved chain in a fresh task worktree; trace emitted control flow from the call returning to P0x843 through B380582 and dispatch_8d6 at B380660, comparing native saved-return contexts with private word reconstruction. Prove a faithful repair, regenerate only post-0s9h2j, compare B, claim and load only a changed unindexed B once; land on a named gain, then generate remaining refused requests.
Background jobs: none. Blockers: no external blocker; saved-return/dispatch disagreement needs tracing. No candidate production change landed.
