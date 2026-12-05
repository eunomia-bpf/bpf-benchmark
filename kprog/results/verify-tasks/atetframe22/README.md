# arm64 Tetragon frame continuation

Snapshot 2026-12-05T15:19:04.889458+00:00. Tetragon retained acceptance: 0/16 before and 0/16 after; zero loads, zero claims and zero new checker verdicts.

## Measured candidate

Candidate e796a52d9cfc91d1e36e31205662412d5ad58f62 generated both representatives with matching start/end source commits and empty source diffs. Both main frames measured 992 B, rounded 992 B; the preceding master-baseline frames measured 856 B, rounded 864 B. Both candidate objects compare different from their retained atetframe20 baseline objects with bsame.py. Neither object was loaded because its frame exceeds 512 B. These are static frame measurements, not new checker verdicts.

post-BZEDvA first crosses 512 B at B1173 and reaches -992 at B182383. post-JJoagQ first crosses at B1031 and reaches -992 at B181258. Direct stack liveness peaks at 952 B at B182384 and B181262 respectively. slots.py checked the dataflow equations at all 522264 and 521271 instructions. candidate21-slots.json retains the deepest reaching stores and their source locations; full reaching stores and liveness are in /workspaces/kprog-raw/atetframe22/slots.json and the request-specific live.json.gz files.

The atetframe20 worktree was saved and removed. Its patches are at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe20-20261205T151413Z. e796a52d9c was not landed.

## Current implementation

Candidate f23998611b63f7568c0ba1bcad678b7a0a782e47 changes the two stack-release loop pragmas from forced unrolling to disabled unrolling, preserving the loop bounds, byte writes and tag updates. Production diff: 2 lines replaced; freeze evidence: 1 row added. The task worktree starts from c57417bc44. kprog/verify is used from candidate f23998611b63f7568c0ba1bcad678b7a0a782e47; no guest loads have run from it.

Generation of the two representatives is running with shell PID 988491 and generator PID 988493. Estimate: 2026-12-05T15:23:57.889458+00:00, based on the preceding 422-second pair generation. Generation alone is limited to 6 GB, with two workers on CPUs 8-19. Expected status: /workspaces/kprog-raw/atetframe22/candidate.rc; log: /workspaces/kprog-raw/atetframe22/generate-candidate.log; objects: /workspaces/kprog-raw/atetframe22/candidate/gen/REQUEST/trusted_arm64.bpf.o. Scratch products: /var/tmp/kprog-tmp/atetframe22/candidate. The session hands off under COMMON.md's no-wait rule.

## Next step

Follow result.md. The remaining fourteen requests have not been regenerated. Performance work and source workloads are unchanged.
