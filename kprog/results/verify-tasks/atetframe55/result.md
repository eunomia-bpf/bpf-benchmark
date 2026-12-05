Candidate commits, unlanded:
cd81132042 — Restore release-predicate dependency candidate ad0ecd4c13.
5f54041170 — Retain code and outer-return tag spill dependencies.
b21ef9a539 — Preserve predicates selecting saved-return tag fallbacks.
Tetragon retained counts: representatives 0/2 -> 0/2; cohort 0/16 -> 0/16. No new verdict; other applications unchanged.
Measured cause: return restore fallback predicates load map scalar storage at offsets 472 / 392; B4148 / B4246 select the scalar fallback, B7154 / B7246 assign tag zero, and B13723 / B13820 refuse at P0x454 / P0x4a4. The earlier physical frames are 552 / 544 B, rounded chains 576 / 544 B.
Checks: four direct tag-dependency cases and a differential constant-fallback control case passed.
Background generation PID 64641; descendants and command names are in background-processes.json. Generation processes have the 6 GB limit. Output: /workspaces/kprog-raw/atetframe55/generate.log, mir/, packed/gen/, lifetimes-ext.json, map-ext-measurements.json, and candidate.rc. Expected completion about 2026-12-05 23:15Z; this is an estimate.
Exact next step: after candidate.rc=0, run bash /workspaces/kprog-raw/atetframe55/continue.sh < /dev/null. It measures both physical frames, compares each B against atetframe54 using bsame.py, claims each changed B, and dispatches only reserved first loads through spark1 on port 19555. Then run collect.py once the result archive arrives, record indexed verdicts, integrate external stages and land with wt.sh only after a named gain; otherwise save and drop.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe55 remains for its running generation; created around 22:47Z, remove by 2026-12-06 01:47Z. Earlier tag-only generation was terminated before producing B; its empty log is retained.
Blockers: candidate first verdicts pending generation; frame bounds remain a measured constraint. No background load or transfer server is running yet.
