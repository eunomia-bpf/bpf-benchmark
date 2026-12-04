# acensus25 result

Snapshot 2026-12-04T11:23:26.763010+00:00. Receipt: kprog/results/verify-census-arm64/20261204T091305Z-refresh.

Production commits: none. Final accepted 221/325 (predecessor census 200/325; retained landed baseline 219/325). Refreshed requests: 103 decided, 3 pending generation errors; 36 first changed-B loads, 67 indexed verdict reuses. All 32 batches collected; all 103 decisions already indexed. No further load or index add was needed.

Process cleanup: generator, driver and both Spark workers exited. Transfer server 3896968 stopped by exact PID. Workspace, spark1 and spark2 have zero remaining census processes.

Closeout action after this receipt commit: bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop acensus24. Record the removal in closeout.json and this result.

Exact next compiler step: address the three Tracee frontend generation errors post-BYpc61, post-JKA8lH and post-xKDiTz. Start from pending.tsv, the named /workspaces/kprog-raw/acensus24/gen/<request>/gen.json files and the pinned source dbab1b11742c1bbe2c18c86433da1383269231f1. All raw generation diagnostics and completed verdict logs remain on the PVC. These three requests have pending current-generation observations; their earlier B verdicts remain in verdicts.tsv.

Next census should import newer landed task acceptances and select only requests still lacking retained acceptance, recording each new B independently. This closeout needs no further generation or load. No blocker to worktree removal; the three frontend errors remain for separate compiler tasks.
