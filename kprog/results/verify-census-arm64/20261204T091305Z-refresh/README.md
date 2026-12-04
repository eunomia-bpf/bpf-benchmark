# arm64 census refresh closeout

Closed observations at 2026-12-04T11:23:26.763010+00:00. Pinned generation source dbab1b11742c1bbe2c18c86433da1383269231f1; verification utility 508fd438b146880fc4b7de0b44b8087745cb7257.

Accepted 200 -> 221/325 relative to the predecessor census. The merged retained baseline is 219/325 after associating post-DVhNxO with landed arange17 commit 612f2d54ccddbcbb624f9fc908e25454bd4a758e (landing head 3eb9689e611dcb4ebb7f3416279a2eda6ae12ab9). The two refresh gains are Tracee post-lsxIbJ and post-tEHD9B.

| Application | Previous census | Retained baseline | Final accepted |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 23/23 |
| cilium | 26/27 | 27/27 | 27/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 6/6 | 6/6 | 6/6 |
| tetragon | 66/114 | 66/114 | 66/114 |
| tracee | 78/154 | 96/154 | 98/154 |
| total | 200/325 | 219/325 | 221/325 |

The 106 selected requests have 103 decided observations (2 accepted, 101 refused) and 3 pending generation errors. The 103 decisions comprise 36 first changed-B loads and 67 durable index reuses. All 32 load batches were collected. Every decided observation is present in the shared verdict index; no add was missing. Retained acceptances were neither generated nor loaded again.

decided.tsv names each decided request, its verdict, first refusal, B index, source and log. pending.tsv names the three undecided requests: post-BYpc61, post-JKA8lH and post-xKDiTz; each frontend compilation exited 1. verdicts.tsv preserves their earlier B verdicts. Its 104 refusal entries therefore include the three earlier B observations, while this refresh has 101 decided refusals. counts.tsv reports accepted totals and pending generation errors separately.

arange17-landing.json records the retained post-DVhNxO source association. index-reconciliation.tsv reconciles all 103 decisions. evidence.tar.gz retains identities, generation metadata and logs. audit.json and closeout.json record closure. The generator, driver and Spark workers exited; transfer server PID 3896968 was stopped. Workspace and both Sparks have zero census processes.

No production changes or timing runs. The next compiler task starts from the three generation-error paths in pending.tsv.

The completed receipt is committed as 88675664e0498b48e385a7478feb625d6e8687d1. wt.sh dropped acensus24 at 2026-12-04T11:24:41Z, before its 12:11Z TTL. The worktree is absent from disk and the Git worktree registry.
