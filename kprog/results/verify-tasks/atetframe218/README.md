atetframe218: local interval-mask lifetimes for released stack tags, 2026-12-06.

Candidate a781f1c682dc60d30b8e5804383b61cb3f902d27 — Materialize release interval masks at each tag update (unlanded unless a landing hash is recorded below).
Restored e15887d196 (504 B, refused at processed 16,777,217, B231568 / P0x598). The predecessor d7b99598bd measured 600 B and had no claim or load. Its completed pipeline was read once.
Added local endpoint materialization before each clipped release interval mask so mask arithmetic is scheduled at the tag update. Ordered independent byte reads and packed sibling tags are preserved. No new persistent cells. Design: "compile-time specialization of trusted interpreter I to P" (kprog/docs/design.md).
62 focused tests pass, including exhaustive clipped intervals and packed sibling equivalence.
The predecessor final frame has eleven spill slots below fp-512, at offsets -520 through -600; predecessor-deep-slots.json records the allocation.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.
Pipeline state: complete.
Frame: 584 B; instructions: 242050; direct accesses below fp-512: 2230.
Worktree outcome: drop; landing hash: none.

Raw output: /workspaces/kprog-raw/atetframe218.
Active processes: driver PID 350811.
Driver launched 2026-12-06T20:50:06Z; expected completion by 21:20Z. Expected outputs: generate.rc, frame-evidence.json, complete.json; eligible changed B additionally gets candidate-comparisons.json, atetframe218-001-result.tar.gz, load-results.json and diagnostic-summary.json.

Exact next step: Use this measured frame and frame-evidence.json to reduce spills in the P0x598 interval-tag change from baseline e15887d196. Preserve ordered byte reads and packed siblings; this candidate has not been claimed or loaded.
Blocker: post-BZEDvA has no accepted landed B.
