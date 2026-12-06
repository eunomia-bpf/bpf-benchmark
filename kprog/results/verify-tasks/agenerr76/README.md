# Tracee fused field comparison candidate

The completed rotating capture of post-xKDiTz B at 20573b5c32 retains 662,421 instruction visits and 10,184 distinct instructions. No diagnostic or ordinary load was repeated in this session. The earlier transfer server PID 181495 is absent; its completed postprocessor records that it stopped the server. Raw evidence is `/workspaces/kprog-raw/agenerr75/diagnostic/full-state.log.gz` and the target instruction evidence is copied into this receipt.

B22943–B22949 map to P+0x4084 (`cmp x12, x8`) and P+0x4088 (`b.eq`). B22943–B22945 have 160 visits each; B22946–B22947 have 226 each; B22948–B22949 have 225 each. B22947 stores the same zero flag value in every captured sample. B22943–B22944 show varying scalar operand identities. B22948–B22949 materialize Z through a redundant identity operation and mask. The hottest captured individual instructions, B21211–B21216, each have 465 visits near P+0x3bf0–0x3bf4. These are captured counts, separate from the indexed processed count.

Candidate c7baba6639 restores the four production files of 20573b5c32, and removes the field-load comparison's redundant Z-materialization block from `arm64_masked_ranges`. The existing `ARM64_SIM_A64_CMP_BRANCH` lowering remains: it calls `ARM64_SIM_L_SET_SUB_FLAGS` with the same operands and width, then performs the original equality/inequality branch directly. Both versions preserve all NZCV bits. No source read, memory access, accepted value domain, or source branch is added or removed. This is an ordinary compiler simplification; checker and runtime paths are unchanged.

The candidate has five changed files, +221/-34 lines including four freeze-opening evidence rows. The restored complete byte-copy helpers pass the compiled 69,632-case differential harness (counts, values, destination bytes and read-call counts). Python syntax compilation passes. These checks do not supply a checker verdict.

| Application and named cohort | Before accepted | After accepted at this receipt | Total |
| --- | ---: | ---: | ---: |
| Tracee: post-BYpc61, post-JKA8lH, post-xKDiTz | 2 | 2 | 3 |

post-BYpc61 and post-JKA8lH retain their earlier acceptances with zero generation and zero loads. post-xKDiTz B at 20573b5c32 retains its refusal: 16,777,217 processed, 272-byte frame, first refusal B22947. Application totals remain with the census. The new candidate has no verdict at receipt time.

Generation PID 191664 runs only post-xKDiTz under the 6 GB process limit, on CPUs 8–19, using the task worktree's generator. The detached pipeline PID 192352 runs outside that generation limit. Expected output is approximately 2026-12-06 01:01 UTC (estimate), under `/workspaces/kprog-raw/agenerr76/`; generation produces `generate.done` and `candidate/<request>/gen.json`. The pipeline performs `bsame.py`, the indexed claim protocol, one eligible changed-B guest load on Spark1, durable index addition, then `wt.sh land agenerr76` on acceptance or `wt.sh drop agenerr76` otherwise. No second capture is scheduled. The worktree was created around 2026-12-06 00:49 UTC and is `/var/tmp/kprog-worktrees/kprog-agenerr76`.

Exact next step: read `pipeline.exit`, `pipeline.done`, `records.json`, and `land.log` or `drop.log`. If the pipeline completed, commit its indexed verdict, bytecode comparison and landing/saved-candidate outcome as a follow-up receipt. If interrupted before comparison, run `driver.py` once after successful `generate.done`; if a claim already exists, collect the existing Spark job rather than claim or load again. The Spark relay request is `spark-relay/req/agenerr76-001.sh`, and returned relay status lives under `spark-relay/res/`. Spark output is `/home/yunwei37/kprog-verify/agenerr76/`. The server PID is written to `server.pid` after generation. Background output and retained evidence stay on the PVC.

Dependency at handoff: generation and the subsequent changed-bytecode verdict are pending. Production candidate c7baba6639 is committed in the task worktree and has not landed at receipt time.
