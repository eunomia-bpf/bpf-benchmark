# arange173: sparse frame-web byte liveness

Candidate source `09fc03c898e694ec344329000fba94927275fbf5` is committed in `/var/tmp/kprog-worktrees/kprog-arange173` and is not landed. It restores the source-region frontend changes through `13e8576cdb` on current master. The byte-liveness representation now uses per-web byte masks at block entries, recomputes successor unions and replays local effects, and retains the previous interference and placement equations. Each invocation of `gen.py` receives a unique temporary directory under its request scratch path.

Validation: 120 deterministic control-flow fixtures with loops, joins, partial stores and dead stores match the dense reference for interference, live-byte peak and packed placement. Four MIR layouts match the allocator at `13e8576cdb`; the permanent fixtures are self contained and compare against the dense equations. The source-region fixture matches 4,096 native executions and retains BTF. There are no saved MIR inputs in arange170 or arange171. No full application or timing run was made.

The synthetic 10,000-web, 60,000-effect liveness fixture records peak process RSS of 368,156 KiB for dense storage and 40,284 KiB for sparse storage. Both report eight peak live bytes and zero interference edges. These are synthetic allocator measurements, not measurements of the four requests. Logs and fixture inputs are retained beside this receipt.

The first generation start was stopped before backend completion after the test fixture was changed to remove its dependency on an unlanded history object. Its logs remain in `/workspaces/kprog-raw/arange173/initial-source-identity/`. No final B, comparison, claim or checker verdict was produced by that start. The final start uses `09fc03c898e694ec344329000fba94927275fbf5`; the driver suppresses automatic source-identity retry and records start/end source identities.

The freeze hook rejected an error-cleanup edit in `kprog/trusted_service.py`; that source edit and its opening row were removed. The unique-directory change is in `kprog/verify/gen.py`. The final worktree is clean.

Background generation driver PID: `1913151`. Active request generation PIDs at receipt time: `1913158` (3JT6pR), `1913156` (fSeJSO), `1913157` (pzCbRM). The queued request is post-7d0EC6. At most three generation processes run on CPUs 8-19, each with a 6,291,456 KiB virtual-memory limit. Guest loads have not started. The driver deadline is `2026-12-07T20:47:22.503901+00:00`; the planned generation cutoff is that deadline. Per-request time and peak process memory are recorded as each request ends. Raw output is `/workspaces/kprog-raw/arange173/`; completion is `generation.rc`, request records are `gen/*/gen.json`, and measurements are `*-memory.json`. The wrapper retains each complete pre-prologue MIR as `<request>-before.mir.gz` before packing starts.

Counts from the predecessor receipt, before -> after this step: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; arm64 275/349 -> 275/349. No census was run. Final entry/helper frames and rounded call chains are pending generation. No bsame comparison, vindex claim, guest load, refusal instruction, processed count or new acceptance exists for this candidate yet.

Next step: when `generation.rc` exists, read the four `gen/*/gen.json` records and `*-memory.json`; record final entry/helper frames and the rounded call chain from artifacts. For each named generated B with a chain at most 512 bytes, compare against its most recent retained B using `bsame.py` and decide by the printed first word. Keep an identical B's verdict; claim each changed B with `vindex.py` and load once only when claim exit is 1, using the arm64 guest path and 16 GiB guest. Record any refusal with P mapping and processed count. Land through `wt.sh land arange173` when the named requests gain; otherwise save/drop the candidate and retain its measured result. If generation fails, diagnose the retained MIR and exact error before choosing the next change. Remove the task worktree within its three-hour lifetime.

Candidate commits:
- `33a84d1801` Keep frame-web byte liveness sparse during arm64 generation.
- `aaed6bcb3e` Limit the frame liveness opening to changed compiler paths.
- `09fc03c898` Keep dense-reference frame layout fixtures self contained.
