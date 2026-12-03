# BCC regression isolation and scalar-offset repair

Run: `/workspaces/kprog-raw/xcensus6/`, 2026-12-03T06:53:32.991744+00:00.
Landed production commit: `9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3`. Verification utility commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`; verification tree `4bab618b8750593eaf1f2ca06a03853834558849`. Source hashes from the worktree before generation match the shared verification utility after loading. Each B was newly generated and loaded once, serially in a 3 GiB, 2-vCPU guest on CPUs 8-9. Generation used at most two processes.

## Introducing commit

Both `post-12BpXc` and `post-hrK7nx` were accepted at historical `e38ac0620c` (xcensus3 receipt) and refused at `5703027559f9294c387e51a8d321792429d81815` in this run. That commit introduced both regressions. Each first refusal is `BPF program is too large. Processed 16777217 insn`, at B188, processed 16,777,217, stack 56. The matching historical generator sources and packet-bounds binary identity are retained in `historical-source.patch`, `historical-tool-sha256.txt` and `points.jsonl`. Empty historical-source equality diff is retained in the raw run.

`5703027559` retained only auxiliary cells at possible native read offsets. B179-B180 subtracts the arena top from an address built from that arena and a loop induction value, yielding `scalar()` despite the bounded induction. B181-B185 computes an auxiliary-cell index and branches over tags; B188 is a tag-word load on the failing traversal. `historical-diagnosis.txt` preserves 37 lines preceding each refusal. The preceding `e38ac0620c` B uses all possible written cells and was accepted with 9,941,172 processed instructions; this run isolates the introducing change without replacing the preceding result.

## Repair and coverage

The change follows `kprog/docs/design.md`, compilation pipeline step 2: specialize the faithful ISA interpreter to P and compile B for the stock verifier. For the existing exact pointer-add template, `(base + offset + induction) - base` becomes `offset + induction`. It cancels only the identical base and exact template/constraints, before pointer-difference anchoring, preserving full-width arithmetic and the scalar induction range. Production code grows by 31 lines in `kprog/x86/packet_bounds_ir.cpp`.

| Request | Retained census | Historical 5703027559 | Candidate |
|---|---|---|---|
| post-12BpXc | refused, B193, 16,777,217 processed, stack 48 | refused, B188, 16,777,217 processed, stack 56 | accepted, 6,822 processed, stack 48 |
| post-hrK7nx | refused, B193, 16,777,217 processed, stack 48 | refused, B188, 16,777,217 processed, stack 56 | accepted, 6,822 processed, stack 48 |

All 25 BCC programs were newly generated from the same candidate source. BCC moves from 20/25 to 22/25; gains are the two requests above and accepted-to-refused transitions are empty. `bcc-transitions.tsv` lists every request. `points.jsonl` records each generation identity, exact B hash, loader status, raw path and log hashes. The source identity during these candidate loads is the task's preceding HEAD plus `candidate.patch`; the committed production source is the same tested change. LLVM module verification and offline positive/negative cases pass: identical-base cancellation, different-base retention and different-template retention. `check-offset.py` and its inputs/output retain those checks.

Remaining BCC refusals: `post-9830Es`, B6697, `R1 invalid mem access 'scalar'`, 1,760 processed, stack 80; `post-AgV8jz`, B120, `dereference of modified ctx ptr R2 off=30 disallowed`, 111 processed, stack 152; `post-U4xewU`, B6775, `R4 invalid mem access 'scalar'`, 1,857 processed, stack 88. Their first summaries are in `vlog-summary.tsv`.

The pre-land production commit was `7cd13c767c2a39ddcf98d11f2106042dd631906b`. Landing rebased it to `9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3`. An empty diff between their parents across x86/stock-path/generation sources establishes equality of the generator base. The shared rebuilt packet-bounds SHA-256 equals the candidate binary SHA-256: `79e3c9804ed0f6315fd8633ac93519a3491fbaf47c0e3292e9d0098614dccd7d`. The task worktree was removed by `wt.sh land`.

## Census accounting and continuation

| Application | Retained accepted / loaded | With this BCC batch |
|---|---:|---:|
| BCC | 20 / 25 | 22 / 25 |
| Cilium | 33 / 64 | 33 / 64 |
| Katran | 1 / 1 | 1 / 1 |
| OTel | 6 / 14 | 6 / 14 |
| Tetragon | 19 / 116 | 19 / 116 |
| Tracee | 17 / 167 | 17 / 167 |
| Total | 96 / 387 | 98 / 387 |

Only BCC was loaded for this fix. The other applications retain the source-specific census results in `kprog/results/verify-census-x86/20261203T0600Z/` (commit `54f4cc6403360b0940c206fd19d7b3a156b735c2`), which also preserves both original transition lists, all source identities and grouped first refusals. The coordinator's next all-program census provides master-wide counts after landing.

`post-JnVyYp` retains its recorded generation cause from that census: llc-18 object emission of packed MIR exceeded the configured 4096-byte BPF stack limit; it has no loader verdict in the 387-load census. Tetragon has one generation error in addition to 116 loads. Three requests in the original census have no P.

Next: consume the landed production commit in the coordinator's next per-program master census. For a new BCC problem, start from `post-9830Es` or `post-U4xewU` in `points.jsonl` and the named raw log; read the one-line summary before its nearby register state. `post-AgV8jz` and `post-JnVyYp` retain their separate causes. No execution or access blocker was observed.
