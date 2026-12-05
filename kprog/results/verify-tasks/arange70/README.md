# Arm64 copy-tail range continuation

Collected phases arange69-003 and arange69-004 exactly once under their original reserved claims. Both B at 53223f8bc4d47fb9d83f999551d99683fc50aa4d were refused at B178031, the 65,537-jump limit, after 7,915,077 processed instructions. Both indexed verdicts and compressed logs are retained. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10. Transfer server PID 189848 matched the arange69 load-server.py command and was stopped after collection.

| Application | Before accepted / total | After accepted / total |
| --- | --- | --- |
| Tetragon | 0 / 15 | 0 / 15 |
| Tracee | 0 / 6 | 0 / 6 |

Candidate 8acba9bb2b1f10ee31338d2d7bf7767f5966e922 expresses the 4/2/1-byte copy tail with one remaining count, shrinking its interval from 0..7 to 0..3 to 0..1. It preserves the original transfer order and source/destination addresses. Emitted old and new C agreed in 4,883 comparisons: every length 0..256 at 19 destination placements, including overlaps; memory contents, all modeled register values and flag operands/widths matched. This check is arithmetic and state equivalence evidence, and is separate from a stock-checker verdict. Production change: 7 added and 5 removed lines in kprog/verifier_shaping.py, plus one freeze-open evidence row.

The candidate resides in the existing arange68 worktree, created around 20:08Z, expires around 23:08Z, and has not landed. Its parent commits are 53223f8bc4d47fb9d83f999551d99683fc50aa4d, 0aefebbc3d1b2dedce5ef62689492b4c6a5e3fcf and be50e07c6ede7204239be5beea7d00bcfc1994d3. Generation runs two workers on CPUs 8-19 with a 6 GiB process limit; guest loads run outside that limit. New B and retained B are compared with bsame.py, and the shared verdict index controls first loads.

Generation and comparison are active at handoff. See result.md for PIDs, expected completion and the exact submission/collection commands. No new guest verdict exists for candidate 8acba9bb2b.
