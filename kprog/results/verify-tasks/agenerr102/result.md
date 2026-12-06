Candidate f495167f066accbccb08b1d30c40fe029f64e89a Preserve arm64 byte-copy bounds across cold preheaders (157 insertions, 79 deletions including checks and freeze evidence); not landed.
Tracee 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. No new verdict yet.
Read existing capture; no second capture or ordinary reload. Measured P0x507c's bound search stops at cold preheader P0x5064; length definition P0x4cf0 and unique edge P0x4cf8 are now retained.
Plan checks: 43 iterator regions versus 3 on starting master; measured header and retained prior structured operations pass, with five negative cases.
Running: generation PID 666006; pipeline PID 667206; transfer server PID 667205. Expected completion about 07:35 UTC, outputs /workspaces/kprog-raw/agenerr102/generate.done, records.json, results/agenerr102-000/, finalize.done.
Next: the detached pipeline completes generation, bsame, claim and one changed-B Spark1 load, then commits final verdicts and lands on named gain or saves/drops the candidate. If pipeline.error or finalize.error exists, inspect it and continue from recorded state without repeating a claim/load.
Blockers: none. Worktree TTL ends about 10:07 UTC; pipeline must finish or save/drop before then.
