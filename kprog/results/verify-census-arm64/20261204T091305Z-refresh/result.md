# acensus25 result

Snapshot 2026-12-04T11:23:26.763010+00:00. Receipt: kprog/results/verify-census-arm64/20261204T091305Z-refresh.

Production commits: none. Final accepted 221/325 (predecessor census 200/325; retained landed baseline 219/325). Refreshed requests: 103 decided, 3 pending generation errors; 36 first changed-B loads, 67 indexed verdict reuses. All 32 batches collected; all 103 decisions already indexed. No further load or index add was needed.

Process cleanup: generator, driver and both Spark workers exited. Transfer server 3896968 stopped by exact PID. Workspace, spark1 and spark2 have zero remaining census processes.

Receipt commit 88675664e0498b48e385a7478feb625d6e8687d1 is pushed. wt.sh drop acensus24 completed at 2026-12-04T11:24:41Z. The worktree is absent from disk and git worktree list; its saved products are under /workspaces/kprog-raw/worktrees-saved/kprog-acensus24-20261204T112441Z. Zero census processes remain.

Exact next compiler step: address the three Tracee frontend generation errors post-BYpc61, post-JKA8lH and post-xKDiTz. Start from pending.tsv, the named /workspaces/kprog-raw/acensus24/gen/<request>/gen.json files and the pinned source dbab1b11742c1bbe2c18c86433da1383269231f1. All raw generation diagnostics and completed verdict logs remain on the PVC. These three requests have pending current-generation observations; their earlier B verdicts remain in verdicts.tsv.

Next census should import newer landed task acceptances and select only requests still lacking retained acceptance, recording each new B independently. This closeout needs no further generation or load. Closeout is complete before the 12:11Z TTL. The three frontend errors remain for separate compiler tasks.
