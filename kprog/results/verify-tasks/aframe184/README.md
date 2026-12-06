# aframe184: tag-update frontend temporary storage

Candidate `cb46104d9c` is saved, not landed. It follows design.md's faithful simulator specialization by clang constant propagation. The predecessor materialization scratch reduction is retained. Zero-mask results use their existing output locals; lane factors share one scratch local. Unsigned arithmetic, tag-word selection and assembly operations remain in the source.

Predecessor `726f8c89f6` promotion completed with exit 134/signal 6, peak 6,186,540 KiB, elapsed 2:39.50; last pass PromotePass on 4,652,813 entry instructions under a 6,291,456 KiB address-space limit.

| Measurement | Before | Candidate |
| --- | ---: | ---: |
| Focused tag-update allocations | 35 | 18 |
| Focused tag-update instructions | 387 | 358 |
| Focused tag cases, each O0/O2 | 99,840 | 99,840 |
| Materialization cases | 5,120 | 5,120 |
| Materialization allocations | 28 | 24 |
| Reduced-module allocations | 657,805 | 580,642 |
| Reduced-module entry instructions, pass count | 4,652,813 | 4,543,877 |
| Reduced-module unnamed temporary allocations | 104,780 | 73,007 |

The tag harness models the BPF zero-mask assembly with equivalent unsigned C and independently checks each word update. BPF frontend accounting retains the assembly. Materialization output hashes match the parent source; materialize-unit.json separately records an earlier same-commit harness invocation.

Request post-5VMIVk production generation: status error, frontend signal 6, 74.8 s; timed worker peak 5,850,152 KiB. Diagnostic g0 frontend: exit 0, 5,061,760 KiB, 54.58 s. Local simplification: exit 0, 2,835,152 KiB, 43.70 s. Diagnostic g0 output is compiler measurement input, not B; BTF-preserving bounded production frontend remains unresolved.

Promotion is running independently, last observed PromotePass on 4,543,877 entry instructions. Worker 137071, Python 137073, opt 138362; expected completion about 11:42Z on 2026-12-06 (estimate). Output paths: /workspaces/kprog-raw/aframe184/{measurement.rc,promotion.time,promotion.log,candidate-instructions.json}; summarize.py writes measurement-summary.json. The task worktree was saved and removed at 11:36:37Z; its saved candidate is /workspaces/kprog-raw/worktrees-saved/kprog-aframe184-20261206T113637Z/.

The 20 named requests still lack B: Tracee 13, OTel 7. This session generated one request and produced zero B; zero B comparisons, claims, loads, verdicts or landings. Application counts retain the aframe171 snapshot: BCC 23/23 -> 23/23; Cilium 27/28 -> 27/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 137/169 -> 137/169; all 260/349 -> 260/349. Indexed coverage remains 260/326. No new census ran.

Next: after measurement.rc exists, run python3 /workspaces/kprog-raw/aframe184/summarize.py and record promotion exit, peak and last pass. If bounded, restore cb46104d9c in a fresh task worktree, implement the BTF-preserving bounded frontend, compare the two prescribed retained refused B with bsame.py, generate the remaining eligible named requests and claim/load each different B once. If promotion still exceeds the limit, trace the remaining 73,007 tmp and 62,250 __a64_l_reg allocations to their source expansions and reduce the largest measured group. Production changes stay saved until the named requests gain.
