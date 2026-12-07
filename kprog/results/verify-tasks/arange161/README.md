# arange161: source-region candidate compilation evidence

Source candidate: `2fe955e751b71ddd62a19422681d032366822491` (unlanded). Candidate commits `4bc334354d`, `f5452f6900`, and `2fe955e751` are saved under `/workspaces/kprog-raw/worktrees-saved/kprog-arange160-20261207T024658Z/`; the predecessor worktree was removed. No production change landed in this step.

The predecessor's completed pipeline reported two generation errors and two generated requests. Its preparation skipped both generated requests because their frames exceeded 512 bytes; no stock-checker verdict had been collected. `pipeline.log` was summarized with the prescribed log reader as unknown, processed count unavailable.

| Request suffix | Candidate result | Instructions | Frame bytes |
| --- | --- | ---: | ---: |
| post-3JT6pR | LLVM Live Interval Analysis: out of memory | unavailable | unavailable |
| post-7d0EC6 | LLVM Live Interval Analysis: out of memory | unavailable | unavailable |
| post-fSeJSO | stock checker refused B80 | 2,918,299 | 3,344 |
| post-pzCbRM | same key; retained refusal after collection | 2,918,299 | 3,344 |

Both generation processes used a 6,291,456 KiB virtual-memory limit. Their retained `generation.log` files identify the failing LLVM pass. Guest loads use a 16 GiB guest without that generation limit.

For post-fSeJSO, the retained previous refused B has 59,122 instructions and a 480-byte frame; the new B's first direct frame reference beyond 512 bytes is B80, opcode 0x72, offset -513. B369 uses offset -3344. The available line record maps these entry initialization instructions to generated line 234 (`#undef ARM64_SIM_STACK_POINTER_WRITE_BINDINGS`), rather than to a native instruction. This mapping limitation is retained in `instruction-evidence.json`.

The earlier B at `5f58291573` keeps its indexed refusal. Its whole-run observer recorded 16,777,217 visits and zero gaps. Native P0x1680 maps to the byte-load region B42116..B42194 with 3,519,418 visits; P0x16d4 maps to B42012..B42109 with 1,812,097 visits; P0x1684 maps to B42175..B42196 with 1,656,291 visits. These observations remain attached to that B, separately from the new candidate's frame evidence.

`bsame.py` comparisons from the predecessor report both generated candidates different from their retained previous B. The index reserved post-fSeJSO's new key for arange161; post-pzCbRM returned busy on that same key and received no separate load. The first transfer (phase arange161-003) stopped before the checker because the artifact's original absolute object path was absent. Its load-error log and guest identity are retained. Phase arange161-004 adds those exact object paths to the transfer archive and uses the existing claim for the first checker load. No second claim was made.

Before -> receipt counts: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 census 264/349 -> 264/349. No new acceptance is inferred from the queued transfer.

Phase arange161-004 completed: stock checker refused B at `2fe955e751` at B80 (`invalid write to stack R10 off=-513 size=1`), processed 80 instructions, reported stack 512. The indexed key is `b8bb1e63d946459a2d4e279e577d997e0fd71a4bfbce00488dc9576b7a2e2125`. Read-only lookups for both generated requests retain that one refusal; no second checker load occurred. The entry-frame refusal precedes the native P0x1680 region. Its BTF source mapping and the earlier P mapping remain separate evidence.

Raw output: `/workspaces/kprog-raw/arange161/`. The corrected transfer and collection completed; collector PID 959470 was stopped after collection. No task jobs remain running. The predecessor's preexisting collector PID 911814 was left unchanged.

This step ends with the measured cause recorded: entry storage exceeds the checker frame limit, and two requests exhaust memory in LLVM Live Interval Analysis. No named acceptance was gained, so the candidate was saved and dropped.

Exact next step: in a new task worktree, use the saved candidate's source-region capture/dispatch representation to reduce live entry storage, with B80/B369 as the frame evidence and Live Interval Analysis as the generation-memory evidence; check the local partition fixture, then generate only the four still-refused requests, compare against the retained B, and load each different B once. The first refusal is before P0x1680, so its incoming-register analysis still refers to the retained 5f58291573 B and existing observer evidence. Benchmark configuration, paper and timing remain unchanged.
