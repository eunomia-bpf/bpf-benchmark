Arm64 Tetragon stack-release lowering with typed frame provenance

Candidate fdadfcf6a6172cb7112eca57a3037a17e9853381 — Group arm64 stack release with typed word-copy provenance — restores the production chain and focused tests of c4a14e57be and applies only the stack-release header delta from de70fd3691. The candidate has 1729 insertions and 117 deletions across ten files, including freeze evidence. Design conformance follows kprog/docs/design.md's faithful ISA interpreter, described as 不插任何检查的纯翻译器. No production change has landed.

Retained evidence: atetframe93 records post-BZEDvA at c4a14e57be refused at the processing limit, 16777217 processed, B179560, mapped to map-lookup expansion P0x1950 in filter_char_buf_equal. atetframe94 measures 698069 of 796510 visits in helper stack cleanup at the corresponding post-JJoagQ call site P0x1900. This candidate brings the measured grouped release into the post-BZEDvA chain. Earlier artifacts keep their indexed verdicts.

Validation: 14 focused provenance and word-copy induction tests pass. A differential executable passes 255025 release-endpoint cases, comparing independent input count and order, byte contents, tag values and tag-update order. Five pipeline Python scripts compile and the generation shell passes syntax checking.

| Application / named scope | Accepted before | Accepted after |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1 |
| BCC, Cilium, Katran, OTel, Tracee | No named requests | No named requests |

These are task counts before generation and checking finish. The other fifteen requests are untouched; no pending candidate is counted accepted.

Generation PID 458594 runs this worktree's gen.py with one worker on CPUs 8-19 and a generation-only 6 GiB limit. Pipeline PID 458830 compares the result with /workspaces/kprog-raw/atetframe92/gen using bsame.py, retains a same verdict with zero loads, and claims a changed B in the shared index. Claim exits 0 retained and 3 busy stop before loading; exit 1 reserved permits one first load. The guest runs with 16 GiB outside the generation limit. Loads use kprog/verify at c65d03ba6587a59916d4e33853e8757c12664b10. The pipeline validates transfer identities and adds each actual verdict to the index. It saves/drops this worktree after packaging and on generation errors; the candidate commit remains in the shared object store.

Spark1 relay request, if needed: spark-relay/req/atetframe96-1.sh. Transfer port: 19696. Server PID is written to /workspaces/kprog-raw/atetframe96/server.pid when started. Raw outputs, logs and scripts remain under /workspaces/kprog-raw/atetframe96/. Generation is running at 2026-12-06T04:09:59+00:00. Estimated generation completion is 04:15Z–04:25Z, followed by transfer and a first guest load if eligible; actual completion is recorded in generate.rc and pipeline-state.json. No session remains waiting.

Exact next step: read generate.rc, comparison.txt, claim.rc, claim.json, pipeline-state.json, pipeline.done, load-results.json, vlog.txt and worktree-drop.log as present. Resolve pipeline-error.txt if present. Collect any existing Spark archive without a new load. Summarize the checker log with coordinator/tools/vlog.py; report verdict, processed count and first refusal B index. On refusal, map that B index using .BTF.ext and the generated source/native proof and retain its P correspondence beside this verdict. On acceptance, restore candidate fdadfcf6a6172cb7112eca57a3037a17e9853381 in a new bounded wt.sh task worktree, refresh freeze evidence as needed, land with wt.sh land, then generate the other fifteen requests. Do not regenerate or reload a request that has since gained a retained acceptance. On a same B or retained claim, keep the retained verdict. On busy, record its owner and let the coordinator continue from the existing reservation.

Blocker to landing: candidate generation and its first verdict are pending. No timing, performance or paper work ran.
