# Tracee per-request compiler shaping

Tested, unlanded candidate cohort: Tracee **0/2 -> 1/2 accepted**, zero accepted requests lost. These counts cover the two named requests; application totals come from the coordinator census.

| Request | Before | After | Processed instructions | Stack |
|---|---|---|---:|---:|
| post-rPCXXl | Refused: program too large, B54967, 16,777,217 processed | Accepted | 9,860,408 | 448 |
| post-lWi6aF | Refused: backtracking idx -1, B1147754, 29,274 processed | Refused: backtracking idx -1, B1367143 | 9,572 | 392 |

The pass-4 translation retains zero-based native byte-copy bounds, invariant type dispatch and numeric iterator bounds proved from existing masks and nonzero branches. Pass 2 folds private tag words and repeated clears of absent stack facts. Full-register recovered reads consume the helper's zero-on-error output. Native P, memory effects, early zero-byte exits, register values and flags retain their modeled semantics. This follows design.md verification and Boundary Rules: specialize the faithful interpreter to P and preserve observed operations and fault behavior.

post-rPCXXl has 74,457 baseline B slots and 67,377 candidate slots. Its retained B54967 maps to native P0x2aa3, the byte read in P0x2a94-0x2ab2. The final bounded fill also covers native memset P0x16f7. The per-region measurements are retained alongside this receipt.

post-lWi6aF remains a B-side refusal. The final location maps to native P0x2e54, an event_data_map byte store with the checker showing a map value of size 32,536 and offset 88. This evidence does not establish a P-side safety failure. Source and branch context are retained.

The candidate was rebased onto 958b9cca08 for final comparisons. The worktree was reaped at 2026-12-03T17:07:13Z before it landed. No production gain from this task is on master. Eleven patches are saved at /workspaces/kprog-raw/worktrees-saved/kprog-xbig-20261203T170713Z/. Executable-section comparisons retain a verdict when B is the same; each different candidate B gets one stock-checker load. programs.json records source commits, B hashes, generation paths and verdict paths. The two final gzip logs are included. kprog/verify tool commits and hashes are recorded under the raw run directory.

Validation: native operand and external-entry matcher checks; 288 copy cases covering bytes, count, final byte, read count, early zero, faults and aliasing; 44 recovered-read cases; 169 packed-tag invalidation combinations. Production changes touch only verifier-facing compiler representation.

Raw retained run data: /workspaces/kprog-raw/xbig/. Generation intermediates: /var/tmp/kprog-tmp/xbig/.
