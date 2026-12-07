# arange172: generation outcomes for region-optimized arm64 lowering

Candidate source: `13e8576cdb5e82db9434204e8564a265c22452a1`. Verification source recorded by the generation driver: `a8a175f07dfddceb184ddb70209e77c37ac75ac2`. Driver 1806506 has exited; `generation.rc` is 1. All four individual `gen.json` records report generation errors. The aggregate `gen/results.tsv` is absent.

| Request | Generation seconds | Peak process RSS KiB | Backend seconds | Backend peak RSS KiB | Last observed entry IR instructions |
| --- | ---: | ---: | ---: | ---: | ---: |
| post-3JT6pR | 5552.575 | 6247884 | 2346.575 | 4703492 | 1792596 |
| post-7d0EC6 | 5589.376 | 6242312 | 2370.893 | 4702592 | 1792596 |
| post-fSeJSO | 2876.909 | 6258664 | 566.427 | 2508088 | 966854 |
| post-pzCbRM | 2675.274 | 6256508 | 628.095 | 2508328 | 966854 |

Each backend invocation completed with exit status 0 and emitted pre-prologue MIR. Generation processes had a 6291456 KiB virtual-memory limit. None reached the driver deadline. Last observed instruction counts come from the final logged SimplifyCFG entry event before backend code generation; they are LLVM IR counts, not final bytecode counts or MIR counts.

post-3JT6pR and post-7d0EC6 report `MemoryError` in `automatic` while calling `pack_frame_webs`. post-pzCbRM identifies `kprog/frame_webs.py:196`, `value = uses[n] | (live & ~kills[n])`, in the byte-liveness fixed point. The source keeps byte masks and before/after liveness for the whole function. The exact inner line for the first two requests is absent from their retained traceback. post-fSeJSO's retained error is `FileExistsError` while creating the generated directory during error recovery; its original exception is absent from the retained record. That request is recorded with this error and its sampled memory, without assigning an unrecorded exception.

Final bytecode, final entry/helper frames and rounded call chains were not emitted. The generation service removed its temporary generated directories after failure, including pre-prologue MIR. No comparison, index claim, guest load, checker verdict, processed count or refusal instruction exists for these candidates. No previous verdict was changed. The retained raw output remains `/workspaces/kprog-raw/arange171/`; `generation-summary.json` gives per-request measurements, source locations, stage commands and exact traceback evidence.

The unlanded arange171 worktree was saved and removed at 2026-12-07T18:44:51Z, within its three-hour lifetime. Its candidate history and diff are retained in `/workspaces/kprog-raw/worktrees-saved/kprog-arange171-20261207T184451Z/`. No production source was changed or landed in this step. No background jobs remain for this task.

Counts supplied by the task, before -> after: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; arm64 275/349 -> 275/349. No census was run.

Next step: restore the saved candidate history in a new bounded task worktree, then change frame-web liveness storage at the measured fixed point so it fits the generation memory limit while preserving the same byte-level live sets and interference relation. Exercise the changed allocator with its native/stack fixtures, generate only these four still-unaccepted requests, record final frames, compare each available fitting B with its latest retained B, and claim/load each changed B once. Preserve diagnostic frame input before generation error cleanup so a remaining memory error retains its MIR instruction and frame evidence. post-fSeJSO also needs its original generation exception retained if error recovery fails again. The current blocker is final frame allocation and bytecode generation; there is no checker refusal to change yet.
