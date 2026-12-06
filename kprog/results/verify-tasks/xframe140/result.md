# xframe140 result

Candidate 246ccd400a0e9db06854b6b0d51f2303d4e0e3ce — Batch aligned stack-byte retirement in four-word groups.
The candidate recovers ca90753fd9's saved lowering chain on current master.
Its shared aligned retirement loop writes four consecutive words per batch
and retains a scalar remainder, one fresh observation per word in increasing
order, the clamped half-open interval, reversed-range behavior, and the
unaligned path. Byte and pointer-tag semantics are preserved.
All 225 tests pass. The added test checks all 1,089 aligned endpoint pairs
in a 256-byte arena with distinct observation values, including all batch
remainder sizes and reversed intervals, with undefined-behavior instrumentation.
Change lines including recovery: production 2078/72, tests 3175/0,
freeze records 27/0 (insertions/deletions). Candidate has not landed.

Completed predecessor: request post-0s9h2j, B at ca90753fd9 refused after
16777217 processed instructions at B432383. The executable BTF record at
B432383 exactly matches reconstructed source line 5783, TEST RAX,RAX at
P0x156a. Frames are 456+0 bytes, rounded chain 480 bytes. Its indexed verdict
stays with that B. The predecessor's single completed load was summarized
with vlog.py; this task made no repeated claim or load of that B.
The retained xframe136 profile at a307b24f61 records 262260 visits each at
shared aligned retirement B443162..B443166 and 2100574/1772776 visits at
P0x1563/P0x1553. This change addresses that shared loop across these sites.
Instruction evidence and the exact BTF/source mapping are kept in raw output.
The completed xframe139 worktree was saved and dropped, and its compiler
intermediates under /var/tmp/kprog-tmp/xframe139 were removed; raw outputs stay.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
These counts retain their previous source/verdict associations.

Pipeline PID 315607, started 2026-12-06T20:16:39Z; expected finish about
2026-12-06T20:25Z. Outputs: /workspaces/kprog-raw/xframe140/{generation.exit,
gen,bsame.log,claim.log,load.json,verdicts,load.exit,pipeline.finished}.
Generation alone has the 6 GiB limit; guest loads run outside it. The driver
compares against ca90753fd9's retained B before claiming. Same retains its
verdict; claim exit 0 retained and 3 busy skip loading; exit 1 reserved permits
one load and records it with add; exit 2 records an input/index error. It checks
the rounded frame chain is at most 512 bytes and .text has at most one helper.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe140; its three-hour TTL expires
2026-12-06T23:13:25Z. The pipeline uses this worktree until completion.

Exact next step: when pipeline.finished exists, read load.json and summarize
each checker log with coordinator/tools/vlog.py; do not repeat the claim or
load. On a named gain, land xframe140 with wt.sh land and generate the other
still-refused requests in the recovered 52-request list. On refusal, map its
first refusal from this candidate's BTF records, record the measured cause,
and save/drop xframe140. Use the retained xframe136 visits for the next change.
If generation is incomplete, finish only the missing step from these outputs.
Only generation and its conditional first load remain; no semantic blocker is
recorded. This session ends while that job runs under the no-waiting rule.
