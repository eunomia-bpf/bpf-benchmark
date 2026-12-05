# Two-byte comparison induction

Candidate 559e2b68ac5fbce0b194bb9694746878921bc13f restores the saved byte-copy candidate and retains the measured comparison-loop induction at P 0xc20..0xc5c as 32 numeric iterations, offsets 0,2,...,62. Native byte loads, equality outcomes, zero exits, flags and register operations remain in order. The standard checker and one-helper layout are unchanged. Production diff: 116 added lines and 11 removed lines across four files, including the restored candidate and three freeze-open rows. The candidate is committed in the task worktree and has not landed.

The planner selected header instruction 776 at P 0xc20. Four negative planner inputs passed: altered stride, odd bound, missing zero initialization, and an extra internal entry. Instruction-level equivalence passed 128 inputs, comparing all loop registers, NZCV flags, ordered byte reads and native exit PCs. A separate 129-case iteration-boundary check passed.

Only post-BYpc61, post-JKA8lH and post-xKDiTz are being generated. Their retained verdicts are three refusals from candidate 3a8c8b6216. Tracee cohort before: 0 accepted / 3 refused. After: 0 retained accepted / 3 retained refused; three candidate verdicts pending. No new claim or load has occurred.

Generation PID 838901 started at 2026-12-05T12:25:49Z, expected approximately 12:30:49Z..12:40:49Z. The generation-only virtual-memory limit is 6 GiB per process; guest loads must run outside it. Generation log and done marker are in /workspaces/kprog-raw/agenerr24/. No transfer server was started. Processes and expected outputs are recorded in processes.json.

## Retained results at 559e2b68ac and e9690d3078

At 559e2b68ac, post-BYpc61 and post-JKA8lH were refused at B5141 after 2,246,391 processed instructions; post-xKDiTz was refused at B7702 after 2,540,453. Each reported a byte-offset interval beyond a 64-byte map value.

e9690d3078 preserves the original comparison on the derived byte offset. All three generated successfully, differed by bsame.py, and received one indexed load each: post-BYpc61 and post-JKA8lH were refused at B24998, and post-xKDiTz at B27445, all after 16,777,217 processed instructions. The candidate remains in task worktree agenerr24. Tracee named cohort: 0 accepted / 3 refused before and after. Both transfer servers stopped after indexing.

One processing-limit diagnostic at e9690d3078 started on Spark1. The raw output and automatic histogram/B-to-P mapping are in /workspaces/kprog-raw/agenerr24/diagnostic26/. processes.json records the active worker, server and postprocessor. The postprocessor stops the server after recording the diagnostic archive.
