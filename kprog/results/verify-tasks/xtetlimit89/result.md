xtetlimit89: scalar-restore candidate committed; first-verdict pipeline running.

Unlanded commits:
a1a674910b Specialize proved four-lane native result stores (restored 8d62330da1).
a8ac3086ac Preserve proved scalar tags across full native stack restores (4 files, +51 production lines).

13 changed-premise rejection checks and 90 optional-cache C equivalence cases pass. P0x210e has RSP=-280, scalar cell -224, no pointer alias. Full 64-bit reads and scalar destination tags are retained; flags and other registers keep their existing operations.

Tetragon landed accepted 0/14 -> 0/14; representatives 0/2 -> 0/2. Candidate verdicts pending. Other applications retain prior counts.

Background pipeline PID 814555; estimated finish 2026-12-06T09:33Z. Raw: /workspaces/kprog-raw/xtetlimit89/. Expected outputs: generation.exit, load-driver.exit, frames.json, post-*-comparison.txt, load-results-all.json, load-post-*/. Worktree: /var/tmp/kprog-worktrees/kprog-xtetlimit89 (at most 3 h).

Exact next step: read completed pipeline outputs; summarize each actual load with vlog.py (verdict, processed, first stop only). On a refusal, map the new first stop from BTF to its native instruction and record the measured cause without another load/capture. On named gains, wt.sh land xtetlimit89, then cover the other twelve still-refused requests. Otherwise wt.sh drop xtetlimit89 after its jobs end, saving committed candidates; remove scratch products and retain logs. If the pipeline failed, continue the lost step using bsame/vindex records to avoid a repeated load. Blocker to landing: candidate verdicts pending. No waiting in this session.
