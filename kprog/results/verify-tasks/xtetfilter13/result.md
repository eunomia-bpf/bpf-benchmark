# xtetfilter13 continuation receipt

Recorded 2026-12-05T07:09:21.946791+00:00.

Tetragon named cohort: accepted 0/14 before, accepted 0/14 at round12; refused 14/14. Application-wide counts remain with the coordinator census. This session performed zero loads and zero regeneration.

## Retained results

- round12 source: `e22c1f9303475867f029e0b21fb0a6861402b87c`. Verification source: `42fcceacadeccb063f960d8a1beeaca6b036c403`. The fourteen generated objects compare equal to round-iterator objects; all fourteen lookups reuse the same indexed refusal, with one matching load. `verdicts.tsv` records the per-request results.
- The retained load stopped at B60580 on the processed-instruction limit: 16,777,217 processed, limit 16,777,216; stack depth 504, max states per instruction 39, total states 545,566, peak states 2,240. `instruction-evidence.txt` preserves the checker's instruction tail. This is the current recorded stopping point after the earlier 65,537-jump result.
- round-iterator source: `40b7952fbf71c4f9341d808a4200f4783d5107db`. Its first guest exited before boot with `qemu_thread_create: Resource temporarily unavailable`; round12 recovered that reservation and recorded its one load. No pending reload is required for those objects.
- Semantic checks in semantic-check.log, semantic-check12.log and semantic-check-advance.log each record 110,294 successor cases and eight rejected mutations; guard-check.log and guard-check12.log record identical cohort replacement dictionaries and rejection of alternate preheader entry/control transfer.

## Current candidate and exact next step

Updated 2026-12-05T07:16:52.963816+00:00.

The fourteen latest objects finished generation at `033abd8f81a42023127cbe1159907be5d5ccf501` in `/workspaces/kprog-raw/xtetfilter11/round-advance/gen/`. The existing postprocessing stopped before any claim or load because it treated bsame.py exit status zero as an equality verdict; bsame.py actually printed `different: rel .relkprobe/trusted sec kprobe/trusted`. The first object's context is byte-identical to round12, and its new index key is `a33a67b8ce0c5cc6b2fa78c63c26a8ff20d35e9a579b10588ead2885678f5145`, with lookup miss.

The recovery script `/workspaces/kprog-raw/xtetfilter13/finish.py` reads the comparison text, pins the generating source, reuses the fourteen generated objects, and uses claim/add for first loads. It runs as PID 568126, with log `/workspaces/kprog-raw/xtetfilter13/finish.log`. It writes comparisons and indexed verdicts to `/workspaces/kprog-raw/xtetfilter11/round-advance/validation.json`; guest outputs go to `round-advance/verdicts/`, with `guest.log`, `guest.exit`, `load.json` and `done` alongside. At this snapshot 14/14 comparisons are recorded. Expected finish: several minutes after this snapshot, including guest startup and one analysis; actual completion is determined from output files.

Next start from `xtetfilter13/finish.log` and `xtetfilter11/round-advance/validation.json`, `guest.exit`, `verdicts/`. Summarize the new log with coordinator/tools/vlog.py. Preserve any index reservation until its actual load result is added; do not launch the load a second time. Then update per-request verdicts and instruction evidence. If the named requests gain, land with `wt.sh land xtetfilter11`; otherwise record the current stopping instruction and use `wt.sh drop xtetfilter11` after the pipeline ends. The worktree is `/var/tmp/kprog-worktrees/kprog-xtetfilter11`; its six production commits remain unlanded.

Raw prior outputs: `/workspaces/kprog-raw/xtetfilter11/round12/`, `round-iterator/`, `round-advance/`; semantic and guard check logs are in their parent. This session generated zero objects and repeated zero loads. The pending recovery performs only the first indexed load of a changed B. No performance run occurred.
