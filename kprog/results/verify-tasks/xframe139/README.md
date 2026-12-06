# xframe139: POP tag normalization

Candidate ca90753fd93c553f8c3877bdc2e00703985ceebf — Normalize POP spilled-scalar tags with an arithmetic word mask.
The candidate recovers the saved 7d073914ab lowering chain on current master.
The new change replaces POP's spilled-scalar tag selector with arithmetic
normalization, preserving raw/metadata reads, saved pointer selection,
destination writes, SP updates and retirement. Both arithmetic operands are
materialized before the mask. All 221 tests pass. The differential test checks
9216 tag/width/destination/value combinations, including all 256 byte-sized
tags, with undefined-behavior instrumentation. Candidate has not landed.
Change lines (insertions/deletions, including recovered chain): production
2068/72, tests 3135/0, freeze records 25/0.

Completed predecessor: request post-0s9h2j, B at 7d073914ab refused after
16777217 processed instructions at B432611. Its preceding BTF record B432607
names POP R15, P0x1582 in the grouped epilogue following the exact P0x157b
record B432505. Reconstruction differs in this record's line number; this
receipt makes no exact-line attribution for B432607. Frames are 464+0 bytes,
rounded chain 480 bytes. The retained xframe136 profile measures the POP/RET
sites together. Its indexed verdict stays with its B. This session summarized
the predecessor log with vlog.py and made no repeated claim or load.
The completed xframe138 worktree was saved and dropped; raw outputs remain.
Its compiler intermediates were removed.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
These counts retain their previous source/verdict associations.

Pipeline PID 299920, started 2026-12-06T20:01:42Z; expected finish about
2026-12-06T20:10Z. Outputs: /workspaces/kprog-raw/xframe139/{generation.exit,
gen,bsame.log,claim.log,load.json,verdicts,load.exit,pipeline.finished}.
Generation alone has the 6 GiB limit; guest loads run outside it. The driver
compares against the retained 7d073914ab B before claiming. Same retains its
verdict; claim exit 0 retained and 3 busy skip loading; exit 1 reserved permits
one load and records it with add; exit 2 records an input/index error. It checks
the rounded frame chain is at most 512 bytes and .text has at most one helper.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe139; its three-hour TTL expires
2026-12-06T22:57:53Z. The pipeline uses this worktree until completion.

Exact next step: once pipeline.finished exists, inspect load.json and summarize
the new checker log with coordinator/tools/vlog.py; do not repeat its claim or
load. On a named gain, land xframe139 with wt.sh land and generate the other
named requests still refused in the recovered 52-request list. On refusal,
map the first refusal from this candidate's BTF records, use xframe136's
retained visits to choose the next lowering change, then save/drop xframe139
and remove its compiler intermediates. If generation is unfinished, finish
only the missing step from these outputs. Only the running generation and
conditional first load remain; no semantic blocker is recorded.
