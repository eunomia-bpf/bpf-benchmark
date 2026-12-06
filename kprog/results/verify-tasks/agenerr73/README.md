# Tracee retained-object state capture

The arm64 rotating state-log diagnostic for post-xKDiTz at c5da14efe2 is running on Spark1 in `/home/yunwei37/kprog-verify/agenerr73`. The driver PID is 1792046 and its guest driver PID is 1792053. This is the permitted diagnostic capture of the retained object. Its indexed refusal remains attached to c5da14efe2: 16,777,217 processed instructions, 288-byte frame, first refusal B19124. This session performed zero B generations and zero ordinary verdict loads.

B19124 maps to generated line 40113 and P+0x3128 (`add x9, x24, #0x18`). Reconstructing source from the retained proof object in the restored candidate gives the same source line as the retained ELF's BTF record. That mapping identifies the stop location; the state-growth region awaits capture analysis.

| Application and named cohort | Before accepted | After accepted | Total |
| --- | ---: | ---: | ---: |
| Tracee: post-BYpc61, post-JKA8lH, post-xKDiTz | 2 | 2 | 3 |

post-BYpc61 and post-JKA8lH retain their acceptances with zero regeneration and zero reload. Full application totals remain with the census.

Saved candidate db2c6151d03adc18d467079b2939e6213532fe6f restores b9ee3c03b2 and c5da14efe2 for source reconstruction (5 files, +219/-8 lines). There is no new measured lowering change or production landing. The worktree was saved under `/workspaces/kprog-raw/worktrees-saved/kprog-agenerr73-20261206T002223Z` and removed within its TTL.

The fresh capture transport serves port 19473. Its server PID is in `/workspaces/kprog-raw/agenerr73/server.pid`. The original input archive's ten manifest files match their hashes; the checker retains its executable mode. Results upload as `agenerr73-diagnostic-result.tar.gz`. Upload triggers `postprocess.py`, which extracts the compressed state log, computes exact per-instruction and 128-instruction-region histograms, maps B19124 and the twelve hottest instructions through retained ELF records and reconstructed source, writes `analysis-summary.json` and `analysis.done`, and stops the transfer server. The full state log remains compressed. Raw evidence stays in `/workspaces/kprog-raw/agenerr73/`.

Exact next step: read `analysis.done`, `analysis-summary.json`, `histogram.json` and `source-map.json`. If capture has not completed, read relay response `agenerr73-003.out` and inspect driver 1792046 on Spark1 without starting another capture. Once available, use the measured largest growth region to choose a semantics-preserving lowering change, restore db2c6151d0 in a fresh task worktree, regenerate post-xKDiTz only, compare with bsame.py and claim the changed B before its sole ordinary load. Land only when this request gains. The indexed refusal and the two recorded acceptances remain unchanged.

Expected finish: roughly 5–10 minutes after guest boot; the completion marker is authoritative. No active task worktree remains. The current dependency is the running capture and its returned state-growth evidence.
