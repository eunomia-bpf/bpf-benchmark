# Arm64 Tracee retained-load provenance and copy-loop diagnosis

Task atrlimit6 inspected the retained continuation5 artifacts without new generation or checker loads. Source inspection started at master `7781c68d58`. No production changes were made.

## Retained per-program results

Baseline run: `arm64_qemu_corpus_19700101_000002_713901`. Its targeted Tracee count is 0/5 accepted. Continuation5 `small1` records 1/2 accepted among two newly generated programs; the three write-tail programs have no result in that phase. These retained results do not update the master application census.

| Request | Baseline | Continuation5 small1 | Processed instructions |
|---|---|---|---:|
| post-1Pr8DN | refused, exploration limit | accepted | 9,471,587 |
| post-tEHD9B | refused, exploration limit | refused, exploration limit at B1363 | 16,777,217 |
| post-BYpc61 | refused, exploration limit | not loaded in this phase | baseline 16,777,217 |
| post-JKA8lH | refused, exploration limit | not loaded in this phase | baseline 16,777,217 |
| post-xKDiTz | refused, exploration limit | not loaded in this phase | baseline 16,777,217 |

The two loaded B came from `continuation5/gen-v7`, as named by the retained input archive. Their generation metadata records source commit `694de620c9bb314224566dbc63c79e61fa249477` plus an uncommitted two-file change of 36 insertions and 6 deletions. `continuation5/comparison.patch` retains that candidate. The later `bridge.patch` and generated `gen-bridge2` objects are a distinct candidate; no bridge2 load receipt was found in continuation5.

The archive's `verify_guest.py` exactly matches the blob at verification-tool commit `8991e944c9c63730bac0b60e84d43ad8ffc7a415`. `retained-load-provenance.json` records its SHA-256, both B hashes, generation identities and the input archive hash. The checker logs remain in `continuation5/small1-verdicts`.

## Native control-flow diagnosis

For post-tEHD9B, the retained B1363 mapping names P address 0xc6c. The component containing 0xc6c is a single acyclic instruction in the copy remainder. The preceding eight-byte copy loop is a different component: six native instructions at 0x63c through 0x650. Its increment and unsigned comparison are already represented in the predecessor candidate. `copy-cfg.json` records the component addresses and evidence hash, computed from retained `post-tEHD9B.native.txt` by `diagnose.py`.

The single-instruction component reported by continuation5 is therefore not the copy-loop component. This diagnosis leaves the source of exploration growth open; it does not establish a P-side defect.

## Exact next step

In a new task worktree at current master, start with `continuation5/comparison.patch`, `continuation5/gen-v7/*/gen.json`, and this receipt's provenance JSON. Port the candidate's supported comparison conditions while preserving current master changes. Generate fresh B for `continuation5/small.tsv` with that worktree's generator and load those new B once. Inspect state growth before the copy remainder for post-tEHD9B, including the 0x63c--0x650 loop and its incoming length bounds. Retained B are not reloaded.

The three write-tail programs still need generated B and per-program loads. Inherited continuation3/4 application generation and continuation5 large generation processes were observed running; this task left them untouched. Coordinate their ownership before starting overlapping work. Raw records and this diagnosis are under `/workspaces/kprog-raw/atrlimit/continuation6/`. The task worktree was dropped after the diagnosis.
