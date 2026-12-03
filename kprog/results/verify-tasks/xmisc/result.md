# xmisc step result

Completed the two 16 GB Tracee verdict-only follow-ups. post-MbcWYu: refused, R3 invalid mem access scalar, B43418, processed 8046, stack 384. post-xphN8u: refused, processed-instruction limit 16777217, last B96982, stack 408. No production change; neither cause is classified as P-side.

Counts against the retained 1140Z census: Tracee 39/165 with 2 loader errors -> 39/167 with 0 loader errors; total 183/385 -> 183/387 checker verdicts. Other applications unchanged. The older census is preserved.

Exact next step: diagnose Cilium post-3K6LOf and post-lPt6tY from kprog/results/verify-census-x86/20261203T1140Z/decisions.jsonl, starting with vlog.py summaries of their retained logs, then register states/branches near the refusing B instruction and its P instruction. Use a fresh task worktree for any generator edit. For later Tracee diagnosis start at kprog/results/verify-tasks/xmisc/{records.jsonl,refusal-excerpts.md,requests.tsv}. The remaining xmisc requests stay pending. No blocker for this completed batch.
