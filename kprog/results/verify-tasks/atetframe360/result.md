Candidate commit: 7c84d8522c6cd286f540be6eb05a2b8837f5877d — Recognize inline source locations in private spill lifetime analysis (unlanded; includes exact 8a2ee35673 source-baseline restoration).
Receipt commit: pending shared receipt commit.
Application counts: arm64 Tetragon post-JJoagQ 0/1 before, 0/1 after; zero new verdicts at receipt preparation.
Retained restoration bsame: same; keeps 8a2ee35673 refusal (16,777,217 processed, B17576/P0x1918; frame 368 B, chain 384 B) without reload.
Measured B17142/P0x18fc, serialized block 4901/original block 2867: fp-264 is original MIR object 104 (dense 25), 51 direct loads and 51 direct stores, private, no map argument address.
491 successor states reach 12 complete overwrites; zero reads before complete write and zero exits before complete write.
Cause: two inline DILocation operands on LDD fail the numbered-only lifetime access grammar, excluding object 104. The candidate accepts inline metadata with existing liveness and escape rules.
Eight focused checks pass; 553 object-104 lifetime endings; all non-private-store MIR lines identical, including native values, map calls and NZCV.
Generation PID 1996927 and follow-up PID 1997608 running; expected finish 2026-12-07T20:48Z. Follow-up compares, measures frames, claims and loads a different B once in a 16 GiB Spark guest, then indexes/summarizes its verdict.
Outputs: /workspaces/kprog-raw/atetframe360/generate.rc, candidate-bsame.txt, candidate-frame.json, claim.json/claim.rc, finish-status.json, load-results.json, vlog.txt. Server/worker PIDs appear in load-submitted.json and relay response atetframe360-1.out when submitted.
Exact next step: read finish-status.json. Accepted: wt.sh land atetframe360 and commit verdict receipt. Refused: record processed/first refusal, wt.sh drop atetframe360 and continue from that instruction. Same/retained/busy: reuse/defer without loading. Error: complete only missing phase, preserving existing claim.
Worktree /var/tmp/kprog-worktrees/kprog-atetframe360 deadline 2026-12-07T23:36Z; previous atetframe358 saved/dropped.
Blocker: candidate generation/load result pending; no further independent task work remains.
