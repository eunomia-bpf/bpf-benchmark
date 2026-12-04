# Tracee frame cohort refresh

Snapshot 2026-12-04T06:08:33.425598+00:00. Generation is pinned to landed source `0a8a2de82dd8a611dbafece6fdddde0a53c17592`.
The fixed census at `252f7ed9822c22cf9d1bf84ffff1127d948164e3` records 28 named requests with 0 accepted / 28 refused; all 28 first refusals are stack writes below -512. Each old verdict remains attached to its old B.

| Application | Named | Before accepted / refused | New B accepted | New B refused | Generation errors | Deferred claims | Claimed / awaiting load | Pending generation |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Tracee | 28 | 0 / 28 | 14 | 14 | 0 | 0 | 0 | 0 |

`programs.tsv` preserves every request's old B, old verdict, current B comparison, source identity and first current refusal. `before-vlog.tsv` and `after-vlog.tsv` are the first summaries read for their logs. `refusal-excerpts.txt` contains local branch and register evidence at current refusals. Every named request has a completed decision for this pinned pass.

Each completed generated B is compared with its census B using executable/data/BTF identity. An identical B retains the old verdict. A different B uses the shared claim protocol, then its first per-program load or an already retained index verdict. `observe.py` records each claim/add operation under the raw run. Comparison classification uses the printed same/different result; `bsame.py` exits 0 for both outcomes.

The load source and actual loader/kernel checksums are in `verification-identity.json`. The guest uses two load workers, 4 GiB and host CPUs 8-19. Generation uses three workers, each under 6 GiB. Raw generation, B, contexts and load output stay at `/workspaces/kprog-raw/xframetr/`.

The first tag-storage representation of post-4ZLWnI has 79 directly sized machine cells plus one byte cell. Applying the existing disjoint-lifetime frame reuse to that completed intermediate reused zero cells; `reuse-inspection.json` and `machine-frame-evidence.txt` record that inspection. The current generator's selected B has a separate retained verdict in the table.

The existing xframe worktree owns the same tag-guarded lifetime change; `lifetime-owner.json` identifies its active source, patch and test records. The separate owner has committed its candidate as `a319524086`; its verification continues in that worktree. `lifetime-check.c` exercises initial reads, overlapping partial invalidation, neighboring cells, zero-length helper writes, narrow-width reads, overwrite, call-frame release and global clear. The same assertions pass with current macros and the candidate macro definitions at GCC O2 with warnings treated as errors; `lifetime-check.log` records that result. The ownership snapshot records the separate candidate before this task completed; its current result remains with that owner.

Production changes: 0 lines. No performance run occurred. This receipt records current landed generator output; application-wide totals remain with the coordinator census.

Completed first-load pass: 14 accepted / 14 refused, from landed source `0a8a2de82dd8a611dbafece6fdddde0a53c17592`. All 28 native-object hashes equal the baseline hashes. No production lines changed in this task. `completion.json` records claim/add totals and completion.

The remaining first refusals comprise 6 stack writes below -512, 5 displaced-context accesses and 2 scalar-pointer accesses and 1 processed-instruction limit. `frame-causes.tsv` names each request, the exact refusing instruction, its source commit, and the deepest direct R10 offset decoded from that B. Direct-offset counts describe the object, not executed paths. `frame-causes-excerpts.txt` records nearby checker branches/registers and bounded object disassembly.
