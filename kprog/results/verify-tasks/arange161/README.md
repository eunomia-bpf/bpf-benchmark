# arange161: source-region candidate compilation evidence

Source candidate: `2fe955e751b71ddd62a19422681d032366822491` (unlanded). Candidate commits `4bc334354d`, `f5452f6900`, and `2fe955e751` are saved under `/workspaces/kprog-raw/worktrees-saved/kprog-arange160-20261207T024658Z/`; the predecessor worktree was removed. No production change landed in this step.

The predecessor's completed pipeline reported two generation errors and two generated requests. Its preparation skipped both generated requests because their frames exceeded 512 bytes; no stock-checker verdict had been collected. `pipeline.log` was summarized with the prescribed log reader as unknown, processed count unavailable.

| Request suffix | Candidate result | Instructions | Frame bytes |
| --- | --- | ---: | ---: |
| post-3JT6pR | LLVM Live Interval Analysis: out of memory | unavailable | unavailable |
| post-7d0EC6 | LLVM Live Interval Analysis: out of memory | unavailable | unavailable |
| post-fSeJSO | generated; corrected transfer queued | 2,918,299 | 3,344 |
| post-pzCbRM | same candidate/context key; busy claim | 2,918,299 | 3,344 |

Both generation processes used a 6,291,456 KiB virtual-memory limit. Their retained `generation.log` files identify the failing LLVM pass. Guest loads use a 16 GiB guest without that generation limit.

For post-fSeJSO, the retained previous refused B has 59,122 instructions and a 480-byte frame; the new B's first direct frame reference beyond 512 bytes is B80, opcode 0x72, offset -513. B369 uses offset -3344. The available line record maps these entry initialization instructions to generated line 234 (`#undef ARM64_SIM_STACK_POINTER_WRITE_BINDINGS`), rather than to a native instruction. This mapping limitation is retained in `instruction-evidence.json`.

The earlier B at `5f58291573` keeps its indexed refusal. Its whole-run observer recorded 16,777,217 visits and zero gaps. Native P0x1680 maps to the byte-load region B42116..B42194 with 3,519,418 visits; P0x16d4 maps to B42012..B42109 with 1,812,097 visits; P0x1684 maps to B42175..B42196 with 1,656,291 visits. These observations remain attached to that B, separately from the new candidate's frame evidence.

`bsame.py` comparisons from the predecessor report both generated candidates different from their retained previous B. The index reserved post-fSeJSO's new key for arange161; post-pzCbRM returned busy on that same key and received no separate load. The first transfer (phase arange161-003) stopped before the checker because the artifact's original absolute object path was absent. Its load-error log and guest identity are retained. Phase arange161-004 adds those exact object paths to the transfer archive and uses the existing claim for the first checker load. No second claim was made.

Before -> receipt counts: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 census 264/349 -> 264/349. No new acceptance is inferred from the queued transfer.

Raw output: `/workspaces/kprog-raw/arange161/`. Collector PID 959470 serves `http://10.42.1.20:19961/`. Relay `arange161-2.sh` starts `/home/yunwei37/kprog-verify/arange161-retry-load/load.py` on spark1; its PID will be in `worker.pid` and the relay result. Expected completion is around 02:55 UTC if relay delivery proceeds. Result paths: `arange161-004-result.tar.gz`, `arange161-004-collect.log`, `arange161-004-verdicts.json`, and `arange161-004-vlog.txt`. Collection checks archive, image, binary and source identities before indexing the observed status. The session ends with that detached collection pending.

Exact next step: read the phase arange161-004 collection files once, retain the first checker result with this candidate, and use read-only index lookup for post-pzCbRM. Do not claim or load either unchanged B again. Stop collector PID 959470 after collection. If no named gain is recorded, use the retained B80/B369 frame evidence and LLVM Live Interval Analysis failures to reduce source-region capture/dispatch live storage before another generation; recover saved commits only inside the next task worktree. P0x1680 incoming-register analysis remains on the retained 5f58291573 B. Benchmark configuration, paper and timing remain unchanged.
