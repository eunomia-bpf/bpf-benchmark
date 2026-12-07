atetframe323: corrected residual-copy dispatch eligibility; candidate generation running.

Production commits (task worktree; unlanded):
65c63892c3 Keep internal residual-copy targets eligible for native dispatch
f0c639737a Select native register-copy residual accesses in one dispatch
c47980bce9 Use exact native word-copy iteration domains
8fc1b4934a Keep native bounded byte comparisons compact
8891ee2604 Preserve scalar induction definitions across known helper returns
f9a339505f Require scalar reaching definitions for difference induction
dca48eeeae Derive native remaining length from its count and unchanged bound

Predecessor candidate 984d09525d produced the same B as 053a0abc93 (bsame digest a70b6d0b84cbb5b16223419efc9289527887cc040912693cf381b3ff7851a900). No new claim or load occurred. Retained refusal: B17039 / P0x19f0 after 16,777,217 processed instructions; direct frame 424 B, rounded 448 B. Earlier 0d8d861ec2: B22412 / P0x1a30 after 16,777,217; d9c4a1e4dd: B55115 / P0x1b78, jump sequence 65,537 after 3,403,351. The retained log has zero logged resumption records, so it supplies no most-visited-loop count.

Cause: production incoming metadata includes internal branch targets. The residual-copy matcher rejected all three candidate entries (P0x14dc, P0x1954, P0x1994) with that metadata; without it the matcher selected three. The new source uses recorded predecessors to distinguish internal targets from outside entries, preserving unknown incoming sources. Production metadata now selects the same three entries. It keeps native accesses, register updates, payload and flags. Five focused tests pass, including all 4096 selectors at seven index boundaries and internal/external entry cases. The new commit changes 2 lowering lines, adds 13 test lines and two freeze-evidence rows. Predecessor worktree saved and removed.

Counts before -> after (named cohort): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Candidate pending; no production landing.

Generation PID 1533761; completion PID 1533762; started 2026-12-07T12:33Z. Expected generation about 12:40Z, dependent first verdict about 12:44Z. Raw outputs /workspaces/kprog-raw/atetframe323/. Worktree /var/tmp/kprog-worktrees/kprog-atetframe323 expires before 15:31Z. Transfer address 10.42.1.20, port 47243. Only generation has the 6 GiB limit.

Exact next step: after completion exits, read finish-status.json, candidate-bsame.txt, candidate-frame.json, load-results.json, vlog.txt and instruction-evidence.json. The pipeline compares against retained atetframe321 B using bsame.py's printed word, records frames, claims a changed B once, and loads a reserved key once on Spark1. Same, retained and busy stop without loading; rounded call chain above 512 B stays unloaded. Do not repeat completed claims or loads. On acceptance, land with wt.sh land atetframe323, then commit the completed receipt and counts. On refusal, record the first B/P instruction and processed count, including available loop visits, save/drop the candidate, and commit the receipt. Finish only a missing phase after a failure; indexed verdicts stay recorded. Loads use unchanged kprog/verify commit 6f5979a76ee584e25d5208d04cb6db9d696d782e.

Blocker: generation and its dependent first verdict are running. Receipt kprog/results/verify-tasks/atetframe323/README.md.
