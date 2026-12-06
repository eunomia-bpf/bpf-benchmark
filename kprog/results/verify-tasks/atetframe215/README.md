atetframe215: constant 16-byte SP writeback specialization, 2026-12-06.

Candidate 8f665b7d7f97751763342ec3fc6f550acc2fb76f — Specialize 16-byte SP writebacks with ordered byte releases (unlanded unless a landing hash is recorded below).
Restored the e15887d196 lineage through 8fb88135bf. Constant SP pre/post deltas of 16 use the fixed-count release; other pre/post deltas retain the general release path. Design: "compile-time specialization of trusted interpreter I to P" (kprog/docs/design.md).
Eleven focused test files passed. Release equivalence covers six constant sizes, dynamic, zero, negative, clipped and wrapped endpoints.

Named request: post-BZEDvA. Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.
Retained B at e15887d196 remains refused at processed 16,777,217, direct frame 504 B. Predecessor 8fb88135bf measured 584 B.
Current pipeline state: complete.
Candidate measurement: direct frame 584 B; instructions 207260; direct accesses below fp-512 3367.
Worktree outcome: drop. Landing hash: none.

Raw outputs: /workspaces/kprog-raw/atetframe214/atetframe215.
Active pipeline processes: driver 312261.
Expected outputs: generate.rc, gen/*/trusted_arm64.bpf.o, frame-evidence.json, candidate-comparisons.json, optional atetframe215-001-result.tar.gz, complete.json. Detached pipeline deadline: 30 minutes after its start; a guest load has no 6 GB generation limit.

Exact next step: Restore candidate 8f665b7d7f97751763342ec3fc6f550acc2fb76f in the next authorized task worktree; reduce its measured frame to at most 512 B while retaining ordered byte-release equivalence before another generation or first load.
Blocker: post-BZEDvA has no accepted landed B.
