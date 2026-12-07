Receipt commit: 7e3a5d1f4a054ce13f4d2cc24f97a4821c21ddd6 — Record private-spill candidate refusal and native outer-counter states (663 receipt/script/evidence lines; zero production lines).
Candidate: 7c84d8522c6cd286f540be6eb05a2b8837f5877d — Recognize inline source locations in private spill lifetime analysis (unlanded; saved by wt.sh drop atetframe360).
Application counts: arm64 Tetragon post-JJoagQ 0/1 before -> 0/1 after. Other applications: no named requests.
Completed pipeline read once; existing first load summarized with vlog.py. No new generation, claim, load or capture.
Candidate B refused at B56803 / P0x1b30: 9,760,705 processed; 65,537-jump sequence limit; frame 368 B, rounded chain 384 B.
Earlier 8a2ee35673 B retains B17576 / P0x1918 / 16,777,217 processing-limit refusal, frame 368 B, chain 384 B.
Measured cause: B56782 / P0x1b1c reads the live outer counter from fp-232; 5,878 printed values are exactly 26,855..32,732. B56803 creates the inner comparison iterator again; the final fp-232 value is 32,733. This live counter cannot be cleared as a dead spill.
Linked proof maps word length to P0x1ad4, zero branch to P0x1adc, and counter/remaining/pointer updates plus equality exit to P0x1b1c..0x1b2c.
Raw evidence: /workspaces/kprog-raw/atetframe362/instruction-evidence.json, outer-counter-evidence.json, native-loop.txt, vlog.txt.
Both task worktrees saved and removed. Candidate saved under /workspaces/kprog-raw/worktrees-saved/kprog-atetframe360-20261207T205325Z/.
Exact next step: establish the reaching native word-length range and nonzero entry paths for every outer-scan entry; lower the exact P0x1b1c induction without enumerating one concrete counter state per iteration, keeping native values, accesses, exits and NZCV. Generate only post-JJoagQ in a fresh task worktree, compare against atetframe360/gen with bsame.py, and claim/load a changed B once when its rounded chain is at most 512 B; land on a named-request gain.
Background task PIDs: none. Blockers: none. This step ends with its measured instruction cause recorded.
