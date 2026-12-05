# Continuation state

Named Tetragon cohort: before 0 accepted / 14 refused; after 0 accepted / 14 refused. Production candidate commits 608cfcdd8d and 53e7a358da remain unlanded. The first candidate generated the retained B and reused its verdict; the second generated different B and received exactly one indexed refusal at B66288 after 16,777,217 processed instructions. Frame 496 B; rounded chain 512 B.

P's interval proof is complete in source-interval.txt: RAX 0..3, RDX 4..16, destination RSP+64..RSP+79. Earlier B's cursor widening is recorded in retained-widening.txt. Latest candidate and verification digest: source2.json. Latest B, artifacts and generation receipt: /workspaces/kprog-raw/xtetlimit4/gen2/. Latest indexed load: /workspaces/kprog-raw/xtetlimit4/load2/ and add2.json. comparison2.txt records the changed B.

Diagnostic PID 1091520, started 2026-12-05T16:53:11Z; estimated finish 2026-12-05T17:00:00Z. Outputs /workspaces/kprog-raw/xtetlimit4/diagnostic/{exit,analyze.exit,analyze.log,histogram.json,diagnostic-summary.json,full-state.log.gz}. It is diagnostic only; preserve the indexed refusal. No other job is pending.

Exact next step: inspect diagnostic/exit and analyze.exit, then diagnostic-summary.json and the measured hotspot's histogram.json state samples. Follow its B-to-P mapping to the counted loop or source instruction before editing. Create a new task worktree and restore the saved candidate patches named below; start from kprog/formal/c/VerifierLoopShaping.h, source-interval.txt and diagnostic/mapping.py. Preserve P's exact byte count and full unsigned-count behavior. Generate the named representative once, compare with gen2 using bsame.py, claim a changed B before its first load, add its verdict, and land only on a named-cohort gain. Do not repeat a completed state capture or load.

Worktree disposition: saved /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit4-20261205T165525Z
removed /var/tmp/kprog-worktrees/kprog-xtetlimit4
