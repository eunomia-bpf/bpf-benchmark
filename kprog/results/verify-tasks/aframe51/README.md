# arm64 bounded-fill continuation

The active request is Tracee post-TNNfTY, vfs_writev_magic_return. Its acceptance count is 0/1 before and 0/1 after this continuation. Tetragon has zero active requests, zero generations and zero loads here; the earlier per-application verdicts remain in their receipts.

Three candidates changed the representation of the same native fill: 251fe3f4bd uses the native extent directly as the numeric iterator end; b9211480b4 completes disjoint tail stores before the bulk fill and inlines the helper; 852b879841 uses numeric iteration for the word and byte tails. Each candidate passed 289,344 differential cases covering exact bytes, extent, offsets 0 through 7, four fill values and maxima 0/7/8/9/63/64/65/256/368/4095/4096.

| Batch | Source | Result | B instruction | Auxiliary stack B | Processed |
|---|---|---|---|---|---|
| batch-001 | 1d98415d0b | load-error | B- | - | - |
| batch-002 | 5201e0349a | load-error | B- | - | - |
| batch-003 | addc1334c2 | refused | B65343 | 480+16 | 16777217 |
| batch-004 | 251fe3f4bd | refused | B49725 | 480+8 | 16777217 |
| batch-005 | b9211480b4 | refused | B58278 | 488 | 16777217 |
| batch-006 | 852b879841 | refused | B14922 | 488 | 16777217 |

B at each source commit retains its recorded result. Batches 001 through 003 were inherited from aframe50. Batches 001 and 002 ended at the source-proof loader; they did not reach a checker verdict. Batches 003 through 006 have durable vindex refusal or acceptance records. Every changed B was compared with its predecessor using bsame.py, claimed before its first load, and loaded once. The inherited source-proof loader reservations for batches 001 and 002 remain owned by aframe50 because the index accepts only accepted/refused results.

The verification source commit is 42fcceacadeccb063f960d8a1beeaca6b036c403. The retained verify-b binary is /workspaces/kprog-raw/aframe22/aframe26/retained-verify-b29; context records retain its SHA-256. Generation used each named candidate in /var/tmp/kprog-worktrees/kprog-aframe50, one worker, and the recorded arm64 kernel BTF. The Spark1 guest performed one load for each new B. Native P, the kernel, the checker and benchmark settings were unchanged. No timing run was performed.

Raw evidence remains at /workspaces/kprog-raw/aframe50/. evidence.tar.gz contains manifests, contexts, generation metadata, checker logs and source-location records. verdicts.tsv is a compact transcription. The three new candidate commits together change one production header by 13 insertions and 14 deletions, with zero test-file changes.

The candidates yielded zero acceptance gain and were saved at /workspaces/kprog-raw/worktrees-saved/kprog-aframe50-20261204T191640Z. The aframe50 task worktree was removed. See result.md for the exact next step.
