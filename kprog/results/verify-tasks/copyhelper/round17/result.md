# Collected prior generation and first loads

The 27 pending round16 requests have settled verdicts. Twelve distinct changed arm64 B received their first stock-checker loads on Spark1; two equivalent requests reused those indexed verdicts. Ten earlier arm64 first loads and the x86 first load were already indexed. Existing acceptances received no regeneration or reload.

New acceptance: arm64 Tracee post-rBe7PB, B generated from landed 29f87edfb9c5c89677d4d8bd0e48cee0d67ecda9, accepted after 612348 processed instructions with stack depth 304. Named-cohort counts: x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 6/28 -> 7/28; arm64 Tetragon 0/2 -> 0/2. Total 13/40 -> 14/40. Application-wide totals remain with the coordinator census.

The remaining 26 named requests have refusal evidence in programs.tsv and refusal-instructions.txt: 23 arm64 processing-limit refusals and three x86 stack-frame refusals. A processing-limit refusal records the checker's processing bound and does not establish a semantic error. Each row retains its B, generation commit, context and actual load log. refresh17-identity.json names the verification tool commit and transferred-file hashes.

The prior generation and load jobs exited. The copyhelper16 worktree was dropped at 11:20Z after collection; its saved state is /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper16-20261204T112008Z.

Next step in this session: finish the arm64 finite-cursor candidate in /var/tmp/kprog-worktrees/kprog-copyhelper17, candidate commit a41a20227e. Baseline master 7912a00351 regenerated post-RWetOk and post-tOqwks with same B and retained refusals, without loads. Candidate generation parent PID 4031988 started about 11:29Z, with output /workspaces/kprog-raw/copyhelper17/candidate-arm64; expected completion about 11:33-11:36Z. Start from generate-candidate.sh, compare-candidate.py, package-candidate.py and collect-candidate.py there. The cursor representation passed 25431 baseline/candidate byte-copy cases. No timing run occurred.
