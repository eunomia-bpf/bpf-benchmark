atetframe319: exact native word-copy iteration domain committed; first candidate verdict pending.

Production commits (task worktree; unlanded):
053a0abc93 Use exact native word-copy iteration domains
223df82aca Keep native bounded byte comparisons compact
e1b18937d1 Preserve scalar induction definitions across known helper returns
815945fb88 Require scalar reaching definitions for difference induction
7af3e059ba Derive native remaining length from its count and unchanged bound
The first four restored dependencies precede 053a0abc93 (12 additions, 5 deletions across lowering, exhaustive test and freeze evidence).

Previous candidate 0d8d861ec2: refused, B22412 / P0x1a30, 16,777,217 processed, direct frame 424 B (rounded 448 B), jump count not present in the first-load log. Its indexed verdict remains with its B. Earlier d9c4a1e4dd: refused, B55115 / P0x1b78, 3,403,351 processed, jump sequence 65,537, frame 416 B. No repeated claim or load of either candidate.

The native word-copy loop at P0x1a30 has an exact domain max(1, bound >> 3). The new iterator carries this count instead of a fixed 511-element domain with a separate native LS exit. Each native load, store, register update and CMP executes in order; the last CMP preserves NZCV. All 14 induction tests pass, including every one of the 4096 source-mask results for ordered accesses, final registers and flags.

Counts before -> after (named cohort): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Candidate pending; no production landing. Verification only.

Generation PID 1505971; completion PID 1505972; started about 2026-12-07T12:03Z. Expected generation about 12:09Z, dependent first verdict about 12:13Z. Outputs /workspaces/kprog-raw/atetframe319/. Worktree /var/tmp/kprog-worktrees/kprog-atetframe319, expires about 14:59Z. Prior atetframe317 worktree saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe317-20261207T120410Z. Transfer address 10.42.1.20, port 47239.

Exact next step: once completion exits, read finish-status.json, candidate-bsame.txt, candidate-frame.json, load-results.json, vlog.txt and instruction-evidence.json. The pipeline compares against 0d8d861ec2 B using bsame.py's printed word, records rounded call-chain frames, claims a changed B once, and loads a reserved key once on Spark1. Same, retained and busy stop without loading; a rounded call chain over 512 B stays unloaded. Only generation has the 6 GiB limit. Do not repeat a claim or load already completed.

On acceptance, land atetframe319 with wt.sh land, then update counts and receipt. On refusal, record B/P, processed count and available jump count next to the retained observations, save/drop the candidate, and commit the receipt. If a phase fails, finish only that phase with existing indexed verdicts preserved. The new load uses kprog/verify commit 6f5979a76ee584e25d5208d04cb6db9d696d782e (the unchanged verification path).

Blocker: generation and dependent first verdict are running. No other task-started job is pending. Receipt kprog/results/verify-tasks/atetframe319/README.md.
