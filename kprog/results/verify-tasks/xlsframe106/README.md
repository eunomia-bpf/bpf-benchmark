Tracee post-LSEu4v: before 0/1 accepted; after on landed source 0/1 accepted. Recorded x86 baseline 299/385; application totals belong to the census.
Production candidates (unlanded):
202aa3773d Restore measured Tracee lowering for byte-copy iteration analysis (saved predecessor chain 0f8f8de78e, 43d8952263, 6ae32bf723, 26f3953e05, 21032bca62).
d9ad69347a Derive native byte-copy exits from the numeric iterator.
Eleven focused tests pass. The 735 byte-copy comparisons check ordered reads and stores, counts, first-zero exits, recovered faults, zero/maximum bounds and overlapping buffers against a native-loop reference.
Previous B at 21032bca62: refused at B304536, processed=16777217, frame=504 B, rounded chain=512 B; vlog summary retained; zero repeated loads.
Current candidate: generation running. New verdict pending; no claim or load yet. The pipeline compares with xlsframe105 using bsame.py, checks the rounded chain <=512 B, then uses the shared verdict index. Same or retained B keeps its verdict; busy skips. A changed B claimed by this call gets one stock-checker load outside the generation process memory limit, followed by indexed verdict recording.
Background: pipeline PID 607915; generation PID 607918. Started 2026-12-06T23:20:38Z. Prior generation took 910.7 seconds; generation expected around 23:36Z, complete pipeline approximately 23:45Z (duration may vary). Outputs: /workspaces/kprog-raw/xlsframe106/pipeline-status.json, gen/, bsame.log, frames.log, verdicts/, summary.log, land.log or drop.log. Automatic final receipt commit follows completion.
Exact next step: After pipeline completion, read pipeline-status.json and summary.log without repeating a claim or load. Confirm landing on acceptance. On refusal map the new first stop to P and diagnose that B once if the processing limit persists. The pipeline saves and drops the worktree when there is no accepted gain.
Blockers: current verdict pending; no landed acceptance gain.
