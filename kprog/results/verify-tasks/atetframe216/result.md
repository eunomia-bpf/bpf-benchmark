atetframe216: counted fixed SP release cursor, 2026-12-06.

Candidate 1a4b012dbb0472da5b20405dc35775c7cef916b8 — Retain a counted cursor for fixed SP release byte reads (unlanded unless a landing hash is recorded below).
Restored candidate 8f665b7d7f. Fixed releases use a single counted byte loop with both original bounds, retaining ordered independent reads and tag resets. Constant SP pre/post deltas of 16 use this fixed-count release. Design: "compile-time specialization of trusted interpreter I to P" (kprog/docs/design.md).
Sixty-one tests in eleven focused test files passed. Release equivalence covers six constant sizes, dynamic, zero, negative, clipped and wrapped endpoints.

Named request: post-BZEDvA. Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.
Retained B at e15887d196 remains refused at processed 16,777,217, direct frame 504 B. Predecessor 8f665b7d7f measured 584 B without a claim or load.
Current pipeline state: complete.
Candidate measurement: direct frame 600 B; instructions 164664; direct accesses below fp-512 2770.
Worktree outcome: drop. Landing hash: none.

Raw outputs: /workspaces/kprog-raw/atetframe216.
Active pipeline processes (expected completion within 30 minutes of driver launch): driver 329822.
Expected outputs: generate.rc, gen/*/trusted_arm64.bpf.o, frame-evidence.json, candidate-comparisons.json, optional atetframe216-001-result.tar.gz, complete.json. Detached pipeline deadline: 30 minutes after its start; a guest load has no 6 GB generation limit.

Exact next step: Restore candidate 1a4b012dbb0472da5b20405dc35775c7cef916b8 in the next authorized task worktree; reduce its measured frame to at most 512 B while retaining ordered byte-release equivalence before another generation or first load.
Blocker: post-BZEDvA has no accepted landed B.
