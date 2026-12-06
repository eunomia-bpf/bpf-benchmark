Candidate (unlanded): 49853da477 Select x86 numeric stack cells from finite native loop indices
Eight restored prerequisites: kprog/results/verify-tasks/xtetlimit48/candidate-commits.txt.
Tetragon before 0/14 accepted, 14/14 refused; candidate after pending.
Native proof: RBX 0,4,8,12; RSP-relative stores 64,68,72,76; numeric words 8,9.
Nineteen boundary checks passed. Prior B retains refusal at B39262, 16,777,217 processed.
Pipeline PID 221256; start 01:18:10Z; generation expected ~01:21Z, guest if needed ~01:26Z.
Raw outputs /workspaces/kprog-raw/xtetlimit48; pipeline.log, generation.exit, comparison.txt, frames.json, claim.json, guest.exit, verdict.json.
Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit48 remains for the pipeline; TTL deadline approximately 03:56Z.
Next: inspect pipeline outputs; bsame same or claim retained/busy means no load. For a reserved changed B the pipeline performs one load and adds its verdict.
On acceptance: wt.sh land xtetlimit48, update 14-request receipt, remove rebuildable scratch. Otherwise save/drop, record verdict and first refusal instruction, and schedule the corresponding compiler step.
Generation exit 0; bsame different; frame 504 B, rounded 512 B; claim reserved; guest running.
Blockers: guest load in progress; no infrastructure blocker recorded.
