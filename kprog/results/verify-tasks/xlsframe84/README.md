# Private frame reaching definitions

Candidate 663a08e4d7: immutable reaching-value rematerialization and private dead-store elimination. Restores scalar frame-layout candidates from 0f1b358e2d.
Tracee post-LSEu4v named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Application totals belong to the census.
Outcome: generation running. Production landed: False. Error: none.
Retained B at 0f1b358e2d is identical to the indexed refused B from xlsframe77: B3 writes at -528, processed 4; rounded call-chain frame 576 bytes. B3 is generated entry-frame initialization before P begins, with no individual P instruction.
Checks: 22 immutable-definition cases and 15 reaching-value cases passed. Offline retained-input analysis: zero constant reloads and zero dead stores removable; the 44-cell/352-byte clique has 23 original volatile cells (184 bytes) and 21 fresh layout cells (168 bytes). Of the fresh cells, 1295 also has partial-width accesses; 20 admit full-width definition analysis, with 367 immutable stores but no load whose incoming values are all one immutable expression. Frame-root reconstruction finds zero removable cells. These measurements describe retained MIR, not the fresh B.
Fresh B frame: null. Fresh B verdict: pending.
Verification driver source: task commit 663a08e4d7; run_guest.sh may use verify_guest.py from shared master, whose exact commit and file hash are written to verification-source-identity.json before a load.
Raw evidence: /workspaces/kprog-raw/xlsframe84.
Exact next step: Read pipeline-status.json, generate.exit, frames.log, bsame.log and summary.log. Complete only a missing step; reuse an indexed or identical B without another load. On retained refusal, address the nonconstant reaching definitions of clique members 1291, 1292 and 1325 using clique-definitions.json and clique-expressions.json; preserve volatile cells 994-1016.
Blocker: no landed acceptance gain.
Pipeline PID 157806; generation PID 157808. Expected generation finish about 2026-12-06T12:20Z; outputs under /workspaces/kprog-raw/xlsframe84.
