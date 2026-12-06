# Map-lookup frame retirement

Candidate 703bbdc42e32aa4e15de37b1de9cffe4e4af19af — Specialize map-lookup stack retirement at proved native origins.
The candidate recovers the saved 8664eae195 chain on current master and
specializes the existing below-SP byte retirement at map-lookup calls with
proved aligned in-arena stack origins. Every helper call, register clobber,
metadata retirement and allocated byte remains. Unknown and unaligned
origins use the existing lowering. All 220 tests pass, including a compiled
comparison of bytes, tags, return value, SP and helper call order with
undefined-behavior instrumentation at every aligned boundary.
The candidate is committed in the task worktree and has not landed.

Completed predecessor verdict: request post-0s9h2j, B at 8664eae195 refused;
one checker load, claim exit 1 reserved, index add exit 0. The first refusal
is B66042 at the processing limit after 16777217 instructions. The preceding
exact reconstructed BTF source record B65898 maps to P0x1563, map lookup.
Frames are 456+0 bytes, rounded chain 480 bytes. This verdict remains indexed.
The retained full-run visit profile attributes 1772776 visits to P0x1553 and
2100574 to P0x1563. The new change handles both measured sites together.
No new ordinary checker load has completed in this task.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
These counts retain their previous commit/verdict associations.

Pipeline PID 269453, started 2026-12-06T19:25:11Z; expected completion about
19:33Z. Outputs: /workspaces/kprog-raw/xframe137/{generation.exit,gen,
bsame.log,claim.log,load.json,verdicts,load.exit,pipeline.finished}.
Generation alone has the 6 GiB limit. The guest runs outside it. The driver
compares against the retained 8664eae195 B before claiming. A same B keeps
its retained refusal; claim exits 0 retained and 3 busy skip loading; exit 1
reserved permits one load; exit 2 records an input/index error. Every actual
load adds its verdict. The driver checks the frame chain is at most 512 bytes
and that .text contains at most one helper.
The worktree remains at /var/tmp/kprog-worktrees/kprog-xframe137 while the pipeline uses it;
its three-hour TTL expires 2026-12-06T22:20:09Z.
The completed xframe136 worktree was saved and dropped; its raw data remains.

Exact next step: after pipeline.finished exists, inspect load.json, summarize
the new log with coordinator/tools/vlog.py, and retain its verdict without a
repeated claim or load. If the named request gains, land with wt.sh land
xframe137 and generate the other named requests still refused in the
recovered 52-request list. Otherwise map the new first refusal and make the
next measured lowering change. Save/drop xframe137 after its pipeline and
candidate disposition; remove its compiler intermediates when no longer used.
Only the running generation and conditional first load remain. No semantic
or publishing blocker is recorded.
