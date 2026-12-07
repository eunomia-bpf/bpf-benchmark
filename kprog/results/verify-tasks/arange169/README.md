# arange169: completed generation evidence for typed object boundaries

Candidate `3450bfe859492cc5ea54121207a2513278586f9f` produced no B for the four named Tetragon requests. Its generation driver ended with status 1. The completed postprocessing state is `loads-submitted` with `jobs=[]`; no Spark worker or verdict file exists. No comparison, claim or load was performed. Collector 1501004 was stopped after collection. No new production change landed and no census was run.

| Request suffix | Generation seconds | Peak process RSS (KiB) | Recorded outcome |
| --- | ---: | ---: | --- |
| post-3JT6pR | 7200.1 | 3401312 | Generation timeout at 7200 seconds |
| post-7d0EC6 | 7200.1 | 3390320 | Generation timeout at 7200 seconds |
| post-fSeJSO | 7200.6 | 4180696 | Generation timeout at 7200 seconds |
| post-pzCbRM | 3328.1 | 4179568 | Worktree removed during generation; import of scalar_payload_layout failed |

These are generation outcomes, not stock-checker refusals. Full request identifiers, source and verification commits, virtual-memory peaks and compiler evidence are in [evidence.json](evidence.json). Original logs and products remain under `/workspaces/kprog-raw/arange168/`. The predecessor worktree was saved at `/workspaces/kprog-raw/worktrees-saved/kprog-arange168-20261207T144357Z`.

The longest whole-function optimizer processes completed in 7241.3, 7244.1, 1976.3 and 1617.7 seconds respectively. The first two processes outlived the generation driver's timeout. They entered NewGVN with 1,491,330 IR instructions; the latter two entered it with 771,663. Final optimizer annotation events recorded 1,414,550 and 742,117 instructions respectively. The largest pass-event intervals were 1009.206, 1036.050, 297.643 and 240.388 seconds; their preceding events were BasicAA, BasicAA, InstCombine and BasicAA. These intervals are not exclusive pass timings. Whole-run peak RSS was sampled, but memory was not attributed to individual passes; the pass with the largest memory use is therefore unavailable. Among separately resource-measured region stages, internalization/inlining reached 2,679,480, 2,680,092, 1,513,624 and 1,512,728 KiB respectively.

Saved pre-layout MIR headers exist for post-fSeJSO (before and ordered) and post-pzCbRM (before). Each has largest stack objects 88 B (id 415), 16 B (id 414), then 8 B; object names are empty. This replaces the predecessor's recorded largest 1,536 B object. All saved headers report stackSize=0 before final layout. Final entry frames and rounded call chains are unavailable for every request. The current candidate has no target instruction evidence because B was not produced. Historical B at `c605af121e` retains its recorded 2,104 B entry frame and first refusal at B1 / R10-1808 after 2 processed instructions; no historical verdict was changed or loaded again.

The generation logs were summarized with vlog.py in [vlog.txt](vlog.txt). They contain no checker verdict, processed count or refusing B instruction. Source identity and the original comparison records are preserved alongside this receipt.

A temporary arange169 worktree restored the four candidate commits on current master to inspect the lowering and its helper layout. It made no further production edits. Its restored commits and freeze-row conflict resolution were saved and dropped at `/workspaces/kprog-raw/worktrees-saved/kprog-arange169-20261207T145956Z`. No worktree remains for this task.

Supplied counts before -> after: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; arm64 264/349 -> 264/349. These are the supplied counts carried forward, not a new census.

Next step: in a fresh task worktree, restore the candidate commits, reduce the measured entry's cross-region live intervals by outlining at source-region boundaries within the existing one-helper layout, and generate the four requests still lacking retained acceptance. Record final frames; an above-512 B rounded call chain stays unloaded. Compare each generated B with its retained B using bsame.py, then claim changed B and load only a newly reserved B once. Preserve native semantics and BTF. Schedule generation to finish before the worktree TTL; do not restore or rerun this completed generation merely to confirm it.

No background jobs remain for this task. Blockers: no generated B, final frames unavailable, and the previous worktree's TTL interrupted the fourth request. The current largest measured object is 88 B; the next change targets whole-entry size and live intervals rather than the predecessor's removed aggregate object.
