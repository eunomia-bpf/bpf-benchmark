atetframe217: interval masks for released stack tags, 2026-12-06.

Candidate d7b99598bd0a34f8cceda597bde8b794b8987477 — Clear released stack tags with bounded interval masks (unlanded unless a landing hash is recorded below).
Restored e15887d196 (504 B, refused at processed 16,777,217, B231568 / P0x598). The predecessor 1a4b012dbb measured 600 B and had no claim or load. Its completed pipeline was read once.
Changed clipped release interval tag resets to a nibble mask over existing release bounds. Ordered independent byte reads and packed sibling tags are preserved. No new persistent cells. Design: "compile-time specialization of trusted interpreter I to P" (kprog/docs/design.md).
62 focused tests pass, including exhaustive clipped intervals and packed sibling equivalence. The backend fixture emits 2 conditional branches for 2 selected words, versus 4 for their prior predicates.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.
Pipeline state: generation.

Raw output: /workspaces/kprog-raw/atetframe217.
Active processes: generate PID 338706, driver PID 341541.
Expected completion: within 30 minutes after driver launch. Expected outputs: generate.rc, frame-evidence.json, complete.json; eligible changed B additionally gets candidate-comparisons.json, atetframe217-001-result.tar.gz, load-results.json and diagnostic-summary.json.

Exact next step: Read complete.json (or pipeline.error). The detached driver measures the frame, compares with the retained B, claims only a different B, and captures the full state log during its first load. Read frame-evidence.json, candidate-comparisons.json and diagnostic-summary.json; do not repeat a claim or load.
Blocker: post-BZEDvA has no accepted landed B.
