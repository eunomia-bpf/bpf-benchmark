# xframe138 result

Candidate 7d073914ab9557034364340409179c871bdb6f8e — Restore POP destination cells with one final value and tag write.
The candidate recovers the saved 703bbdc42e lowering chain on current master.
The new change selects the final full-width non-SP POP value and tag before
one register-cell write. Raw byte reads, saved representative reads, SP updates
and retirement remain. Narrow and SP destinations keep their width transfer.
All 221 tests pass, including 576 differential tag/width/destination/value
combinations with undefined-behavior instrumentation. The candidate has not landed.
Change lines (insertions/deletions, including recovered chain): production
2062/72, tests 3135/0, freeze records 23/0.

Completed predecessor: request post-0s9h2j, B at 703bbdc42e refused after
16777217 processed instructions. First refusal B431161 maps through the exact
reconstructed BTF source record B431159 to P0x157b, POP RBX. Frames are 456+0
bytes, rounded chain 480 bytes. Its indexed verdict remains unchanged; this
session summarized its log with vlog.py and made no repeated claim or load.
The retained xframe136 profile measures the adjacent POP sites together.
The completed xframe137 worktree was saved and dropped; raw outputs remain.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
These counts retain their previous source/verdict associations.

Pipeline PID 285945, started 2026-12-06T19:48:42.147909+00:00; expected finish about
2026-12-06T19:57Z. Outputs: /workspaces/kprog-raw/xframe138/{generation.exit,
gen,bsame.log,claim.log,load.json,verdicts,load.exit,pipeline.finished}.
Generation alone has the 6 GiB limit; guest loads run outside it. The driver
compares against the retained 703bbdc42e B before claiming. Same retains its
verdict; claim exit 0 retained and 3 busy skip loading; exit 1 reserved permits
one load and records it with add; exit 2 records an input/index error. It checks
the rounded frame chain is at most 512 bytes and .text has at most one helper.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe138; its three-hour TTL expires
2026-12-06T22:44:04.501525+00:00. The pipeline uses this worktree until completion.

Exact next step: once pipeline.finished exists, inspect load.json and summarize
the new checker log with coordinator/tools/vlog.py; do not repeat its claim or
load. On a named gain, land xframe138 with wt.sh land and generate the other
named requests still refused in the recovered 52-request list. On refusal,
map the first refusal using this candidate's exact BTF source records and
use xframe136's retained visits to choose the next lowering change. Then
save/drop this worktree and remove its compiler intermediates. If generation
is unfinished, finish only the missing step from these recorded outputs.
Only the running generation and conditional first load remain; no semantic
or publication blocker is recorded.
