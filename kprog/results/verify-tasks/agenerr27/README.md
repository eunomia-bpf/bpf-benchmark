# Arm64 Tracee comparison interval and state evidence

The named cohort remains 0/3 accepted and 3/3 refused. Candidate `293dc6ce94` generated all three programs. Each generated B differed from its retained predecessor and received exactly one stock-checker load under its reserved verdict-index key. All three loads are recorded as refused at 16,777,217 processed instructions with stack depth 464+0. There was no acceptance gain, so the candidate was saved and worktree `agenerr24` was dropped. No production change landed.

| Request | Earlier B at e9690d3078 | B at 293dc6ce94 | Stopping B |
| --- | --- | --- | --- |
| post-BYpc61 | refused, 16,777,217 processed | refused, 16,777,217 processed | 7282 |
| post-JKA8lH | refused, 16,777,217 processed | refused, 16,777,217 processed | 7282 |
| post-xKDiTz | refused, 16,777,217 processed | refused, 16,777,217 processed | 28893 |

## Captured state evidence

The repaired postprocessor unpacked the existing diagnostic archive for B at `e9690d3078649813c8b5dfff26c86300b5c8be6b`. The archive and compressed state log remain under `/workspaces/kprog-raw/agenerr24/diagnostic26/`. The captured buffer contains 529,559 instruction visits across 19,123 distinct instructions. This diagnostic leaves the indexed verdict unchanged.

B5215, B5216 and B5217 each have 832 captured visits and map to P `0xcf4: cmp w8, #0x3e; 0xcf8: b.eq ...`. R1 and R4 at B5215, and R4 at B5216, have sampled values 0,2,...,62. B5378, B5379 and B5380 each have 831 captured visits and map to P `0xe68: add x10, x23, x8`. B5378 has differing R3 map-value pointer intervals. The full histogram is `/workspaces/kprog-raw/agenerr24/diagnostic26/histogram.json`; the compact evidence and archive digest are in `instruction-evidence.json`.

The earlier B at `559e2b68ac` was refused at B5141, a byte read at +2 from a 64-byte map value with pointer upper offset 62. The native equality exit precedes that read, so the continuing even counter values are at most 60. Candidate `293dc6ce94` restores the numeric iteration expression from `559e2b68ac` and expresses that existing bound as an identity clamp immediately before the last address construction. It preserves the original reads, flags, exits and final counter. The checker subsequently reaches its processing limit on all three requests.

## Validation and provenance

The instruction-level comparison passed 128 cases, checking all loop registers, NZCV flags, ordered byte reads and native exit PC. Four matcher exclusions passed: changed stride, odd bound, changed initialization and external entry. Each generated B contains one helper function in `.text`. These checks are recorded in `instruction-check.json`, `planner-check.json` and `helper-layout.json`.

Generation and verification source: `293dc6ce947ed8413b8292a6a140d869e5060136` (the full hash is in `summary.json`). The generation limit was applied only to generation subprocesses. The loads ran on the existing arm64 guest path on spark1 and spark2. Returned image, checker, input archive and result-member digests were checked before the verdicts were indexed. The transfer server is stopped and no jobs remain pending.

The initially selected transfer port served an earlier completed task. Neither attempted worker started a guest; the dedicated server then selected port 42635, and its request manifest was checked before starting the named loads. `/workspaces/kprog-raw/agenerr27/transport-note.txt` records this transport repair.

## Saved changes and next step

`293dc6ce94` has 11 production insertions and 4 deletions in `kprog/verifier_shaping.py`, plus one freeze-open row. The existing unlanded predecessor commits `559e2b68ac` and `e9690d3078` are retained with it. The recovery patch is `/workspaces/kprog-raw/agenerr27/candidate-recovery.patch`; the complete saved worktree is `/workspaces/kprog-raw/worktrees-saved/kprog-agenerr24-20261205T132144Z/`.

Continue from `result.md`. All three indexed refusals and their B remain available under `/workspaces/kprog-raw/agenerr27/`. A new ordinary load of an unchanged B is unnecessary.
