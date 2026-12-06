# xframe143 result

Candidate e951bb6775fad352698c8587fb01442325afd99d — Use one unsigned interval for full-width saved-cell reads.
Recovered the saved 5f7e05f834 lowering chain on current master and changed
all full-width saved-cell readers, including the measured POP sites, from
`tag != 0 && tag < SPILLED_U8` to unsigned `tag - 1 < SPILLED_U8 - 1`.
Narrow reads retain their existing equality test. Pointer selection, native
bytes, stack transitions and retirement retain their existing semantics.
223 tests passed in 3.742 s, including 102,400 differential tag/position
cases across byte and packed cells, with undefined-behavior instrumentation.
Change lines including recovery: production +2,085/-74 (4 files),
tests +3,248/-0 (18 files), freeze records +23/-0 (1 file).
Candidate has not landed.

Predecessor pipeline.finished is 2026-12-06T20:46:43Z. Its load.json records
one indexed stock-checker load: B at 5f7e05f834 refused, processed 16,777,217,
first refusal B432166, frames 472+0 bytes, rounded chain 480 bytes.
The preceding BTF record B432161 exactly matches reconstructed source line
5807, `X86_SIM_L_EXEC_POP_DEFER_STACK(X86_RBX);`, at P0x157b (`pop rbx`).
The retained full-run profile at 246ccd400a measures 8,755,586 POP visits
(52.19% of 16,777,217). No predecessor claim or load was repeated.
Its worktree was saved/dropped and compiler scratch removed; raw data remain.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
Each verdict stays with its B and generating commit.

Pipeline PID 355357, generator PID 355360; started 2026-12-06T20:53:10Z.
Expected finish about 2026-12-06T21:01Z. Driver: /workspaces/kprog-raw/xframe143/pipeline.sh.
Outputs: /workspaces/kprog-raw/xframe143/{generation.exit,gen,bsame.log,claim.log,
candidate-layout.json,load.json,verdicts,load.exit,pipeline.finished}.
Generation uses CPUs 16-19 with the 6 GiB per-process limit. The conditional
first load uses CPUs 12-15 and a 16 GiB guest outside that limit. Its driver
compares against xframe142's retained B and stops on bsame same; otherwise
claim 0 retained and 3 busy skip loading, 1 reserved permits the first load,
and 2 records an input/index error. Actual verdicts are added to the index.
The driver checks rounded frame chain <=512 and at most one .text helper.
No new candidate frame or acceptance is claimed yet.
Worktree /var/tmp/kprog-worktrees/kprog-xframe143; created 2026-12-06T20:50:12.084584+00:00; TTL ends
2026-12-06T23:50:12.084584+00:00.

Exact next step: once pipeline.finished exists, inspect generation.exit and
load.json and summarize any new checker log with coordinator/tools/vlog.py.
Do not repeat completed claims or loads. On a named gain, land xframe143
with wt.sh land and generate the other still-refused requests from the
recovered 52-request list. On refusal, map this B's first refusal through
its BTF records and record the measured cause before saving/dropping the
candidate. On bsame same, retain xframe142's refusal and save/drop xframe143;
the interval simplification produced no new B, so the next change must
combine the saved-cell read and final POP transfer while retaining typed
pointer selection. Remove compiler scratch when the step using it ends.
The only remaining step depends on the running pipeline, so the session ends.
