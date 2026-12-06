# xtetlimit56: dead upper-byte liveness during specialization

Tetragon retained accepted 0/14 before; currently accepted 0/14. Retained refused 14/14 at B generated from 92dcc3c834. Candidate at 21fa46ce4a935b831d8d7f92bf1d59d97e58191e: pending. Candidate has not landed. A pending candidate adds no new application verdict.

The retained ordinary verdict remains refused at B32524/P0x20cb after 16,777,217 processed instructions, frame 504 bytes rounded to 512. This session reuses the existing diagnostic and performs no diagnostic capture.

## Source proof and change

Restored the saved candidate stack in /var/tmp/kprog-worktrees/kprog-xtetlimit56. Image-bound instruction effects and the actual source CFG establish that upper RBP bits after P0x1d25 and P0x1d29 have zero reads before a full definition, across 293 reachable addresses. The first definitions on those paths are P0x20fb, P0x2130, P0x2182, and P0x28fe. The low byte is read at P0x1d29 after P0x1d25 and P0x1d2c after P0x1d29. Each evidence path retains its native instruction addresses and bit mask in rbp-byte-liveness.json.

The specialization selects only low-byte register logical operations for which every successor path proves the remaining bits unobserved before a definition. It rematerializes the exact low native byte before the original operation. Every wider read before a definition prevents selection; high-byte sources, incomplete effects and incomplete successors prevent selection. The original operation computes the same low-byte result and flags. Seven selected operations include the two measured RBP operations. Seven CFG unit cases and 786,432 independent byte/result/flag cases passed.

Production candidate 21fa46ce4a935b831d8d7f92bf1d59d97e58191e: eight files, 904 insertions and 39 deletions, including the restored predecessor stack. Design sentence: kprog/docs/design.md, 按程序特化 step 2, “simulator 在编译期针对这份数据做特化”. Verification source identity is in source-identity.json. P, checker, benchmark settings and paper are unchanged.

## Generation and handoff

Generation completed successfully at candidate 21fa46ce4a. bsame.py reports different executable relocations. The new frame is 504 bytes rounded to 512. vindex claim returned reserved (exit 1), and the first guest load is active. Comparison, frame, claim and context files retain the exact artifacts and load identity.

Raw output: /workspaces/kprog-raw/xtetlimit56/. Pipeline PID 369323; active at this receipt: True. Generation uses one worker on CPUs 8–19 and a 6 GB address-space limit around generation only. The load runs outside that limit. Each changed B is compared with bsame.py and uses vindex claim/add; retained and busy claims skip loading. Fresh generation and guest outputs are under gen/ and load/.

Expected generation completion: approximately 2026-12-06 02:52 UTC; a first guest verdict, if needed, approximately 03:02 UTC. These are scheduling estimates, not measurements. The task worktree remains available to its running pipeline and continuation, within its three-hour TTL. background-jobs.json records the process snapshot.

Exact next step: Read generation.exit, comparison.txt, frames.json, claim.json and load-driver.exit from the running pipeline. The pipeline compares against retained B at 92dcc3c834, claims the changed executable, loads once outside the generation memory limit, and indexes its verdict. On acceptance, land 21fa46ce4a with wt.sh land xtetlimit56; otherwise record the exact indexed refusal, save/drop the worktree, and continue from that measured instruction.
