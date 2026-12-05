# Arm64 aligned copy-tail join candidate

Candidate ecdd5fd057 derives W9 after the optional 4-byte and 2-byte stores from the saved aligned entry and remaining-length bits. Original native loads, stores, register updates other than those two joins, tag transitions, and the exit remain in place. The matcher checks the exact local instruction graph, rejects external interior entries, and proves aligned zero-extended reaching definitions. The candidate adds 81 production lines and one freeze-open row in its task worktree; it is not landed.

Equivalence checks passed for all 40 combinations of the five measured entry offsets and eight tail lengths, including store widths, addresses, order and final W9. All 640 initial-tag cases preserve tag transitions at the same stores and aligned slot. One positive matcher case and two rejection cases passed. Python compilation and git show --check passed. The first check invocation lacked the module search path; the corrected invocation passed before generation.

Tracee named cohort: before 2/3 accepted, 1/3 refused; after 2/3 retained accepted, 1/3 retained refused. post-BYpc61 and post-JKA8lH retain their accepted B. post-xKDiTz retains its refusal at B28382 after 16,777,217 processed instructions. No new generation has completed and no new B has been loaded at this receipt. Application-wide counts remain with the coordinator census.

Generation PID 69273, launched at approximately 2026-12-05T18:10Z, uses three workers on CPUs 8-19 with the 6 GB limit on generation only. Estimated finish 2026-12-05T18:25Z is an estimate. Raw output: /workspaces/kprog-raw/agenerr45/generate.log, generate.done and candidate/. The task worktree remains /var/tmp/kprog-worktrees/kprog-agenerr45. The source commit is ecdd5fd057; verification-tool commit is the same source commit.

The generation script runs driver.py after successful generation. It compares each B with the latest indexed B using bsame.py, retains an identical B's verdict, and uses vindex claim for a changed B. It creates input archives and jobs.json for reserved first loads; it does not start a guest. The driver is adapted from agenerr40 and has not yet run in this session. The task prompt expressly requests the two accepted siblings when their code is affected; their changed B receive new verdicts beside the retained acceptances.

Only background generation remains; this session ends under COMMON.md's no-wait rule. No infrastructure blocker remains.
