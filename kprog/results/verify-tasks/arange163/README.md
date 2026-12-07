# Typed source-region boundary state

Candidate source is 8ffb9e6be3, unlanded. The recovered boundary implementation is ee3ad704b4 with fixture extension b5ec351ae0. e2c7874ee2 replaces private pointer captures with typed fields, cf1d165ad0 derives anonymous aggregate types from original declarations, and 8ffb9e6be3 fixes the anonymous-record fixture member names.

The final local fixture matches 4,096 host executions across private arrays and anonymous records, canonical pointer identity, backward edges, early returns and nested cleanup. BTF, one stack map and one entry remain present. The first corpus attempt at e2c7874ee2 exposed anonymous aggregate type spelling; its errors remain under the raw root. The initial record fixture used a member name expanded by the existing variable macro; the final fixture uses a distinct member name and passes.

## Predecessor generation

B at 2fe955e751 retains its recorded B80/R10-513 refusal and 3,344-byte entry frame. Generation at 58def06f07/ee1703e574 produced the following records, with no emitted B or new checker verdict:

| Request | Peak process RSS, KiB | Entry frame | Outcome |
|---|---:|---|---|
| 3JT6pR | 6022304 | unavailable | generation process reached 6 GiB virtual-memory limit |
| 7d0EC6 | 6022992 | unavailable | generation process reached 6 GiB virtual-memory limit |
| fSeJSO | 4626724 | unavailable | final object emission exceeds configured 4096-byte backend stack bound |
| pzCbRM | 4625776 | unavailable | final object emission exceeds configured 4096-byte backend stack bound |

The predecessor region-0 private array copies are 216/512/88 bytes in each direction for post-fSeJSO. Typed state retains the same copies for post-fSeJSO; post-3JT6pR and post-7d0EC6 retain 216/512/112 bytes in each direction. `boundary-copy-measurements.json` records the optimized region-0 observations. Final entry frames and peak RSS at 8ffb9e6be3 are pending generation completion.

Counts before → snapshot: named Tetragon 0/4 → 0/4; Tetragon cohort 0/17 → 0/17; Tracee cohort 1/6 → 1/6; supplied arm64 264/349 → 264/349. These counts retain the supplied census and prior verdicts.

## Active verification handoff

Raw outputs are `/workspaces/kprog-raw/arange163/typed/`. Generation uses three workers on CPUs 8–19 with 6 GiB limits on generation processes. The after-generation pipeline analyzes frames, compares each emitted B with the retained B, consults the verdict index, claims eligible changed B once and submits a 16 GiB guest load. Its collector adds each completed verdict to the index and summarizes checker logs with `vlog.py`. A retained match or a busy claim skips the load. Guest loads have no generation memory limit.

PIDs: generation 1091876; pipeline 1091878; collector 1091877 (port 19964, pod 10.42.1.20); region observer 1092290. Expected generation/first-load outputs roughly 04:25–04:55 UTC, with actual progress in `pipeline-state.json` and `generation.rc`. The predecessor collector 996594 and the first-attempt collector 1089559 were stopped after both pipelines completed with zero jobs. The arange162 worktree was saved and dropped at 04:02:38 UTC.

Exact next step: read `generation.rc`, `pipeline-state.json`, `instruction-evidence.json`, `candidate-comparison.json`, `load-records.json` and each `*-verdicts.json` once they exist. Read the observer's final `region0-storage.json` for post-pzCbRM. Reuse completed comparisons, claims and loads. For a busy cross-request equivalent, use read-only lookup after the owner's indexed verdict is available. Record each final frame, peak RSS, verdict, processed count and first refusal instruction. On a named gain, land with `wt.sh land arange163`; otherwise save/drop the worktree after all generation and packaging have finished, and record the measured instruction cause. Stop collector 1091877 after all uploads/collectors finish. Commit the final receipt through `csub/commit.sh`.

Worktree `/var/tmp/kprog-worktrees/kprog-arange163` began about 03:58 UTC; its 3-hour deadline is about 06:58 UTC (reaper starts about 06:43 UTC). Candidate generation and packaging use this source tree, which remains present for those jobs. The candidate has no named acceptance yet. The next compiler decision depends on final frames/verdicts and the retained private-array copies.
