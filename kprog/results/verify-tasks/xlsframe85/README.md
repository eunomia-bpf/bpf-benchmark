# Private frame reaching definitions

Candidate 0958163687: explicit traversal of immutable reaching definitions. Restores 663a08e4d7, whose generation stopped in recursive tracing before producing B.
Tracee post-LSEu4v named cohort: before 0 accepted / 1 refused; retained after 0 accepted / 1 refused. Fresh generation has its own verdict only when reported below. Application totals belong to the census.
Outcome: generation running. Production landed: False. Error: none.
Retained B at 0f1b358e2d is identical to the indexed refused B from xlsframe77: B3 writes at -528, processed 4; rounded call-chain frame 576 bytes. B3 is generated entry-frame initialization before P begins, with no individual P instruction.
Checks: 22 immutable-definition cases, 15 reaching-value cases, and four deep traversal cases passed. The predecessor raises RecursionError on the 1501-block constant case. Predecessor offline retained-input analysis: zero constant reloads and zero dead stores removable; the 44-cell/352-byte clique has 23 original volatile cells (184 bytes) and 21 fresh layout cells (168 bytes). Of the fresh cells, 1295 also has partial-width accesses; 20 admit full-width definition analysis, with 367 immutable stores but no load whose incoming values are all one immutable expression. Frame-root reconstruction finds zero removable cells. These measurements describe retained MIR, not the fresh B.
Fresh B frame: null. Fresh B verdict: pending.
Verification driver source: task commit 0958163687; run_guest.sh may use verify_guest.py from shared master, whose exact commit and file hash are written to verification-source-identity.json before a load.
Raw evidence: /workspaces/kprog-raw/xlsframe85.
Exact next step: Read /workspaces/kprog-raw/xlsframe85/pipeline-status.json, generate.exit, frames.log, bsame.log and summary.log. Complete only a missing step; reuse an indexed or identical B without another load. On retained refusal, address the nonconstant reaching definitions of clique members 1291, 1292 and 1325 using /workspaces/kprog-raw/xlsframe84/clique-definitions.json and clique-expressions.json; preserve volatile cells 994-1016.
Blocker: none; generation and its subsequent comparison/load are running.
Pipeline PID 172340; generation launcher PID 172342; generation process PID 172343. Expected generation finish about 2026-12-06T12:18Z; outputs under /workspaces/kprog-raw/xlsframe85.
