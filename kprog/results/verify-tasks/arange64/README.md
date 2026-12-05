# Arm64 copy destination metadata

Candidate 19ceb00a96 restores the saved copy-region candidate on current master and gives stack tag slot 38 an independent metadata word. The copy destination interval expressions are retained.

The arange63 capture of post-3JT6pR at d41aeaec92 recorded 637,398 instruction visits. B12533 through B12537 each occur 4,105 times; B12538 occurs 4,023 times. B12533 maps to the byte load at P 0xc08. The following saved-base read maps to the store at P 0xc0c. The captured fp-200/R3 values differ in neighboring tags; their slot-38 tag, bits 24 through 27 in that candidate layout, is always 6. R1 differs between zero and the interval 0..255. The capture describes the retained processing-limit verdict and adds no load.

The representation check covers 256 slot counts, 526,336 four-bit tag roundtrips and zero overlapping cells. Python syntax compilation and git diff whitespace checks pass. Emitted frame sizes and checker acceptance are pending generation. No performance runs were started.

Named cohort accepted/total: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. Newly indexed loads: zero at this receipt. Candidate production diff: 546 additions and 13 deletions outside documentation; freeze records: 3 additions. No test code was added.

Verification tools remain the current master versions pinned by the candidate parent 8974ae7635; prepare.py packages the task worktree's identical verify_guest.py, and the established arm64 verify-b binary. No production change has landed.
