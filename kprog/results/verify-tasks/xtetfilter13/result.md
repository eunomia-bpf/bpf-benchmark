# xtetfilter13 continuation receipt

Recorded 2026-12-05T07:09:21.946791+00:00.

Tetragon named cohort: accepted 0/14 before, accepted 0/14 at round12; refused 14/14. Application-wide counts remain with the coordinator census. This session performed zero loads and zero regeneration.

## Retained results

- round12 source: `e22c1f9303475867f029e0b21fb0a6861402b87c`. Verification source: `42fcceacadeccb063f960d8a1beeaca6b036c403`. The fourteen generated objects compare equal to round-iterator objects; all fourteen lookups reuse the same indexed refusal, with one matching load. `verdicts.tsv` records the per-request results.
- The retained load stopped at B60580 on the processed-instruction limit: 16,777,217 processed, limit 16,777,216; stack depth 504, max states per instruction 39, total states 545,566, peak states 2,240. `instruction-evidence.txt` preserves the checker's instruction tail. This is the current recorded stopping point after the earlier 65,537-jump result.
- round-iterator source: `40b7952fbf71c4f9341d808a4200f4783d5107db`. Its first guest exited before boot with `qemu_thread_create: Resource temporarily unavailable`; round12 recovered that reservation and recorded its one load. No pending reload is required for those objects.
- Semantic checks in semantic-check.log, semantic-check12.log and semantic-check-advance.log each record 110,294 successor cases and eight rejected mutations; guard-check.log and guard-check12.log record identical cohort replacement dictionaries and rejection of alternate preheader entry/control transfer.

## Current candidate and exact next step

The existing detached worktree `/var/tmp/kprog-worktrees/kprog-xtetfilter11` is at `033abd8f81a42023127cbe1159907be5d5ccf501`. Its six production commits remain unlanded. The existing generation and comparison/load pipeline is `/workspaces/kprog-raw/xtetfilter11/round-advance/run.sh`, with finishing logic in `finish.py`. It generates the fourteen at that commit, compares each to round12 with bsame.py, claims changed objects, loads each new indexed B once, and adds its verdict. Preserve its running processes and reservations.

Next start from `round-advance/run.log`, `source.json`, `validation.json`, `guest.exit`, and `verdicts/`. Summarize any new log with coordinator/tools/vlog.py; inspect the final refusal instruction if declined. If the named requests gain acceptance, land with `wt.sh land xtetfilter11`; otherwise record the current stopping instruction and use `wt.sh drop xtetfilter11` after the pipeline ends. Keep per-request verdicts tied to their generating commit. No performance run is required.

Raw prior outputs: `/workspaces/kprog-raw/xtetfilter11/round12/`, `round-iterator/`, `round-advance/`; check logs are in their parent. The active pipeline snapshot below records process IDs and expected completion.

```text

```

Expected output: round-advance/validation.json and run.log, with guest results under verdicts/ if a first load is needed. Generation usually takes about 90 seconds per request with three workers; the pipeline is expected to finish within several minutes of this snapshot. Actual completion is determined from the outputs.
