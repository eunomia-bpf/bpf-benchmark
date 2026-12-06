atetframe219: release interval updates using existing bound and tag registers, 2026-12-06.

Candidate 47d5384cb9d318ca854c2588825b283da7db04f4 — Reuse clipped bounds and packed tag registers for release updates (unlanded unless a landing hash is recorded below).
Restored e15887d196 (504 B, refused at processed 16,777,217, B231568 / P0x598). The predecessor a781f1c682 measured 584 B and had no claim or load. Its completed pipeline was read once.
Computed each interval-tag update in three existing operands: the packed tag word and two clipped endpoints. The complete arithmetic update consumes those registers together and stores the result before another tag-word read; per-word masks do not remain live across subsequent updates. Ordered independent byte reads and packed sibling tags are preserved. No new persistent cells. Design: "compile-time specialization of trusted interpreter I to P" (kprog/docs/design.md).
63 focused tests pass, including exhaustive clipped intervals, packed sibling equivalence and execution of the emitted bytecode against the interval formula.
The earlier 600 B frame had eleven spill slots below fp-512, at offsets -520 through -600. The immediate predecessor measured 584 B. The candidate uses no new persistent cell.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.
Pipeline state: complete.
Frame: 600 B; instructions: 258058; direct accesses below fp-512: 3664.
Worktree outcome: drop; landing hash: none.

Raw output: /workspaces/kprog-raw/atetframe219.
Active processes: driver PID 374406.
Driver launched 2026-12-06T21:12:28Z; expected completion within 30 minutes. Expected outputs: generate.rc, frame-evidence.json, complete.json; eligible changed B additionally gets candidate-comparisons.json, atetframe219-001-result.tar.gz, load-results.json and diagnostic-summary.json.

Exact next step: Read frame-evidence.json and the captured MIR manifest; localizing the complete three-register release-tag update still exceeds the frame bound. Start the next P0x598 change from the 504 B e15887d196 baseline and reuse its existing stack allocation. Preserve ordered byte reads and packed siblings; this candidate has not been claimed or loaded.
Blocker: post-BZEDvA has no accepted landed B.
