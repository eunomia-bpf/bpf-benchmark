# xlimit44 continuation

Tracee post-g3rXmG recorded counts remain 0 accepted / 1 refused. Candidate verdict pending at 1c0811b8ed0774835d2e24a549d5e75c542712c5; production is not landed.

Exact next step: read /workspaces/kprog-raw/xlimit44/candidate-state.json and generate.exit. Driver PID 51601, expected finish 2026-12-05T17:52:55.767973+00:00; worktree /var/tmp/kprog-worktrees/kprog-xlimit44. If generation succeeded, the existing pipeline performs frame analysis, bsame against xlimit43, and the single indexed load. Preserve any recorded verdict; do not repeat its load. If the pipeline is still running, retain it. Read failures from generate.log or pipeline.log with a bounded summary.

When the candidate is accepted, land with coordinator/wt.sh land xlimit44 and update this receipt with the indexed verdict and resulting commit. If refused, summarize its log with coordinator/tools/vlog.py, map the refusing instruction using xlimit43/map-refusal.py adapted to xlimit44, and preserve the candidate with wt.sh drop xlimit44. Update counts and record the exact next compiler step. Worktree TTL is 3 hours; drop or land before it expires. Compiler scratch: /var/tmp/kprog-tmp/xlimit44. Raw logs and outputs stay under /workspaces/kprog-raw/xlimit44.

Start source review at kprog/verifier_shaping.py:x86_component_remainders and kprog/x86/micro-prog/generate_micro_sim_proofs.py:captures. Matcher and dominance evidence are committed alongside this result. Candidate commits: 7afaa61ef0 and 1c0811b8ed.
