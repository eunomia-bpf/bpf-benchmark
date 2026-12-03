# Tracee named-program closure

The named Tracee set changes from 3/4 to 4/4 accepted, one gain and zero losses. post-xphN8u is accepted: 5,690,932 processed instructions, stack depth 432. post-MbcWYu is accepted with its changed B: 70,382 processed instructions, stack depth 384. post-Fd6x8u and post-JV8ZuE have canonically unchanged B and retain their accepted verdicts. Counts cover these four requests.

Generation source: 40a2a9f26fa0c5937e1352c1abcd7f71e82f3fa4. It already contains production a4c89340fb96c45b91243dc9539df5484e9298a9, Preserve native byte-copy loop ranges in single-function B. That change retains native scalar ranges, unsigned caps, exact copy induction and exits, remaining-space arithmetic and live flags. This session required no production edit. The predecessor shared-copy patch was inspected and left unlanded. Generation ran in the prescribed xmisc13 worktree with no source diff; the worktree was removed after the verdicts.

The predecessor captured an explicit guest OOM kill with 5 GB and obtained the original repeated B's first checker verdict with 16 GB. Its final shared-copy candidate was refused at B127615, P0x29e4, where a stack-tag branch consumed a bufs map-value pointer (xmisc12/final-p-mapping.txt and bounded-index-verdicts). Current single-function copy shaping avoids that shared-copy merge. All four native P proof objects compare byte-identical to the predecessor; native-equivalence.tsv retains hashes.

All four B objects were generated once and compared canonically with the predecessor using bsame.py. Only the two changed B were loaded, once each, in one 16 GB guest, two vCPUs on host CPUs 18-19. The other two retain verdicts without loads. The guest completed with exit 0 and both loads have explicit accepted receipts. Guest kernel and memory diagnostics, one-line verdict summaries, generation provenance, object hashes and comparisons are retained here. Raw B objects remain in /workspaces/kprog-raw/xmisc12/current13-gen/.

Verification source: 2bd897813666ac8b475ef08c9d874681cc8c03e8. verification.sha256 identifies the scripts, loader executable and image. Verification sources did not change between generation and completion. The native P, loader, checker and timing paths have no source changes here.

The assigned step is complete. Next: incorporate these per-request outcomes in the coordinator census at their recorded source commit. No task background process remains. No blockers.
