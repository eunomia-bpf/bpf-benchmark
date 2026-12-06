xtetlimit86: retained-bytecode diagnostic launched; static CFG and instruction evidence complete.

Unlanded restoration commit:
- fc9fea6e64 Restore bounded cursor candidates for comparison-state analysis (9 production/authorization files, 1543 insertions, 39 deletions; restores f4574e23cc and b1449f073e; no new lowering).
Saved and removed task worktree: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit86-20261206T085532Z.

Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14. Representatives accepted 0/2 -> 0/2. Other application counts retained. No generation, bsame comparison, ordinary load, claim or add was performed. Retained post-13aOPX B at b1449f073e remains refused: 16,777,217 processed, stop B30808, frame 496 B. The read-only verdict-index lookup retains key 68f95aac86d56adf77051185171e31d5c27f6107236ae3866fb4a4cb85ba3b2c.

Static native CFG P0x1cf5-P0x20fb contains 240 instructions, 17 calls, 53 branches, 29 full-width r12 comparisons. BTF maps 2680 source records to P. predicate-chain.json records comparison/branch pairs and shared rejoin targets. Dynamic state-growth location remains pending.

Running diagnostic driver PID 775352; QEMU child PID 775379. Started 2026-12-06T08:51:29Z; expected completion about 08:57-09:02Z. Outputs: /workspaces/kprog-raw/xtetlimit86/diagnostic/{exit,full-state.log.gz,histogram.json,analyze.exit} and /workspaces/kprog-raw/xtetlimit86/{diagnostic-summary.json,instruction-counts.json}. The driver runs analysis and compression after its one capture, without changing the indexed verdict. No generation memory limit applies to this 16G guest.

Exact next step: inspect diagnostic exit and analyze.exit; summarize its checker log with vlog.py; inspect histogram.json hotspots and sampled differing states against predicate-chain.json/B-source-map.json. If analysis or compression did not execute, run diagnostic/analyze.py once and gzip full-state.log after success; do not repeat the diagnostic load. Record the measured instruction and carried predicates. Restore fc9fea6e64 in a fresh task worktree only when implementing the resulting semantics-preserving lowering; retain full comparisons and frame <=512 B. Then generate the two representatives, compare bsame, claim/load changed B once, and land only on named gains; cover the remaining twelve after gains.

Blockers: no environmental blocker observed. State capture is the remaining dependency; no new lowering is selected before its evidence.
