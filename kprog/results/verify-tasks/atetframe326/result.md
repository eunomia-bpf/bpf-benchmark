atetframe326: recorded d4f4135cc6 refusal and comparison-loop trace; countdown candidate generation running.

Production candidate (unlanded): 2ed32b23be54289aeceb37e9c553a0a4dfec6d22 Count down the exact native byte-comparison domain.
The predecessor chain was restored onto 9711938b20; production-commits.txt lists all nine candidate-chain hashes. No production landing. atetframe324 was saved and removed through wt.sh.

The first load of B at d4f4135cc6 refused after 16,777,217 processed instructions at B63545 / P0x1b3c. B changed versus atetframe323. Direct frame 424 B, rounded call chain 448 B. Its indexed refusal is retained. Earlier B at 65c63892c3 refused at B63563 / P0x1b44 after 16,777,217. The d4f4135cc6 log has 119,987 instruction records and zero resumption records. Its most frequent backward transition is B63557 -> B63520, 3,252 logged transitions, from P0x1b44 to the P0x1b30 comparison header. B63553..B63557 and B63520 each occur 3,252 times. These are logged trace counts.

The new lowering counts down min(native length, source cap + 2), deriving the native index as limit minus remaining. Native reads, exits, register updates and NZCV stay in order. Fifteen focused tests pass: six comparison tests (including compiled emitted C index sequences, 64-bit unsigned length boundaries, access traces and flags), five residual-copy tests and four difference-induction tests. Production delta: 5 added / 4 removed lowering lines; test delta 14 / 6; two freeze-evidence rows.

Counts before -> after (named cohort): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Candidate pending.

Generation PID 1561553; completion PID 1561554, started 2026-12-07T13:02Z. Expected generation about 13:10Z, dependent verdict about 13:14Z. Outputs /workspaces/kprog-raw/atetframe326/. Worktree /var/tmp/kprog-worktrees/kprog-atetframe326 expires before 16:00Z. Transfer address 10.42.1.20, port 55735. Generation alone has the 6 GiB limit; the guest has 16 GiB.

Exact next step: after completion exits, read finish-status.json, candidate-bsame.txt, candidate-frame.json, load-results.json, vlog.txt and instruction-evidence.json once. The pipeline compares against retained atetframe324 B using bsame.py's printed word, records frames, claims a changed B once, and loads a reserved key once on Spark1. Same, retained and busy stop without loading; rounded call chain above 512 B stays unloaded. Do not repeat completed claims or loads. On acceptance, land with wt.sh land atetframe326 and commit the completed receipt and counts. On refusal, record its first B/P instruction and processed or jump count, histogram the existing first-load trace beside prior-loop-visits.json, then save/drop the candidate and commit the receipt. Finish only a missing phase after failure. Indexed verdicts stay recorded. Loads use unchanged kprog/verify commit 6f5979a76ee584e25d5208d04cb6db9d696d782e.

Blocker: generation and its dependent first verdict are running. Receipt kprog/results/verify-tasks/atetframe326/README.md.
