atetframe321: prior verdict recorded; register-copy residual candidate committed and generation running.

Production commits (task worktree; unlanded):
984d09525d Select native register-copy residual accesses in one dispatch
9c04796cbf Use exact native word-copy iteration domains
26930e42d1 Keep native bounded byte comparisons compact
b153e8ecb9 Preserve scalar induction definitions across known helper returns
e6467dc193 Require scalar reaching definitions for difference induction
bdc0d54f32 Derive native remaining length from its count and unchanged bound
The candidate adds 67 lowering lines, 76 test lines and two freeze-evidence rows; restored dependencies precede it.

B at 053a0abc93: refused at B17039 / P0x19f0 after 16,777,217 processed instructions; direct frame 424 B, rounded 448 B. This is the retained first-load verdict from atetframe319. B at 0d8d861ec2: refused at B22412 / P0x1a30 after 16,777,217 processed instructions, frame 424 B. B at d9c4a1e4dd: refused at B55115 / P0x1b78 after 3,403,351 processed instructions, jump sequence 65,537, frame 416 B. No repeated claim or load.

The new candidate selects the native register-backed 4/2/1-byte copy tail in one residual-bit dispatch. It keeps the original ordered accesses, modular index updates, payload register, flags and exit. The matcher excludes external block entries and register/base aliases. Native instruction matches in the named request: P0x14dc, P0x1954 and P0x1994. Three residual-tail tests pass, including all 4096 selectors at seven index boundaries; four word-copy induction tests pass. Previous atetframe319 worktree saved and removed.

Counts before -> after (named cohort): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Candidate pending; no production landing.

Generation PID 1522482; completion PID 1522483; started 2026-12-07T12:21Z. Expected generation about 12:28Z, dependent first verdict about 12:32Z. Raw outputs /workspaces/kprog-raw/atetframe321/. Worktree /var/tmp/kprog-worktrees/kprog-atetframe321 expires before 15:14Z. Current transfer address 10.42.1.20, port 47241. Only generation has the 6 GiB limit.

Exact next step: once completion exits, read finish-status.json, candidate-bsame.txt, candidate-frame.json, load-results.json, vlog.txt and instruction-evidence.json. The pipeline compares against retained 053a0abc93 B, using bsame.py's printed word; records frames; claims a changed B once; loads a reserved key once on Spark1. Same, retained and busy stop without loading; rounded call chain above 512 B stays unloaded. Do not repeat completed claims or loads. The mapping script recognizes emitted native-PC comments inside the residual dispatch.

On acceptance, land with wt.sh land atetframe321, then commit updated receipt and counts. On refusal, record first instruction B/P and processed count beside the earlier observations, save/drop atetframe321, and commit the receipt. On a failed phase, finish only that phase and preserve indexed verdicts. Loads use the unchanged kprog/verify commit 6f5979a76ee584e25d5208d04cb6db9d696d782e.

Blocker: generation and its dependent first verdict are running. No other task-started job is pending. Receipt kprog/results/verify-tasks/atetframe321/README.md.
