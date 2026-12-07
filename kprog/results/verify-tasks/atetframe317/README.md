atetframe317: compact bounded byte comparison committed; first candidate verdict pending.

Production commits (task worktree; unlanded):
3c2db11a4a Derive native remaining length from its count and unchanged bound (restored e668d6393a and its dependencies).
8626cbed39 Require scalar reaching definitions for difference induction (restored eba48598be).
50adb4f1a3 Preserve scalar induction definitions across known helper returns (restored d9c4a1e4dd).
0d8d861ec2 Keep native bounded byte comparisons compact (7 additions, 8 deletions; lowering, test, freeze evidence).

Prior candidate d9c4a1e4dd received exactly one stock-checker load: refused at B55115 / P0x1b78 after 3,403,351 instructions, jump sequence 65,537, frame 416 B. The comparison B at 51466d1844 was refused at B54705 / P0x1b3c after 3,400,277 instructions, jump sequence 65,537, frame 416 B. Both verdicts remain with their B. The d9c4a1e4dd first-load log contains zero resumption records, so no new branch-frequency counts are available. The earlier retained capture recorded B8061/P0x1a54=2056, B8150/P0x1aa4=2056, B8014/P0x1760=1186, B7999/P0x1760=1182, B8059/P0x1a50=1028. These describe that earlier capture only.

Measured instruction: B55115 compares the case-folded native bytes and branches on inequality at native P0x1b78. The native inner comparison was expanded across its complete 100-iteration domain. The new lowering uses four-way partial unrolling. It retains the same native iteration domain, full 64-bit length comparison, memory-read order, early exits, final counter and flags. All 128 affected lowering tests passed across 23 files. No timing or paper changes.

Counts before -> after, named cohort: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Candidate pending; no production landing.

Background generation PID 1491106; completion PID 1491107; started 2026-12-07T11:47:46Z. Expected generation about 11:53Z and dependent first verdict about 11:57Z. Worktree /var/tmp/kprog-worktrees/kprog-atetframe317 expires about 2026-12-07T14:46Z. Raw outputs /workspaces/kprog-raw/atetframe317/. Previous worktree saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe315-20261207T114805Z. Transfer address 10.42.1.20, port 47235.

Exact next step: once completion exits, read finish-status.json, candidate-bsame.txt, candidate-frame.json, load-results.json, vlog.txt and instruction-evidence.json in the raw directory. The detached pipeline compares against d9c4a1e4dd B with bsame.py, records rounded chain frames, claims changed B once and loads only a reserved key on Spark1. A same result or retained/busy claim stops without loading. Generation alone has the 6 GiB limit. No repeated claim or load is needed for an indexed verdict.

On acceptance, land atetframe317 with wt.sh land before TTL, then commit the final receipt and update named counts. On refusal, record the mapped first refusal, processed count, jump sequence and available branch counts; save/drop the candidate and commit its evidence. A frame over 512 B stays unloaded. If any phase fails, finish only that phase while preserving existing claims and indexed verdicts. If only jobs remain, hand off their PIDs and output paths.

Blocker: generation and the dependent first verdict are running. Receipt kprog/results/verify-tasks/atetframe317/README.md.
