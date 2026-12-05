# Arm64 Tracee state-capture continuation

The named Tracee cohort retains 0/3 accepted and 3/3 refused. Each of post-BYpc61, post-JKA8lH and post-xKDiTz retains its indexed refusal at B source commit 293dc6ce94, with 16,777,217 processed instructions. This session generated zero B and performed zero ordinary loads. Its dedicated state capture of the retained post-BYpc61 B is running on spark1; it leaves the indexed verdict unchanged.

The candidate chain was restored in worktree agenerr28 as c888b8ee99, a9a42c7104 and 790fcf4f51. Its contents were saved at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr28-20261205T133236Z and the worktree was removed. No new production implementation or production landing was made.

The diagnostic uses the retained B and verify_guest.py from agenerr27's transferred workspace, the arm64 guest image, and the existing log-level-6 capture helper. The native program and checker are unchanged. The source and verification commit for the B are 293dc6ce947ed8413b8292a6a140d869e5060136. The retained B identities and prior log paths are in /workspaces/kprog-raw/agenerr28/before.json.

The collector receives the compressed archive on the Workspace PVC, computes its digest, extracts the state histogram, includes B7282 explicitly, and maps the hottest instructions through BTF source records. It writes capture-summary.json, histogram.json, source-map-post-BYpc61.json and collect.done under /workspaces/kprog-raw/agenerr28/. It stops the dedicated transfer server after successful collection. The capture's uncompressed state log is compressed before transfer.

## Running jobs

spark1 diagnostic driver PID 1653511 and guest PID 1653517 started about 13:28:33Z on 2026-12-05. Estimated completion is 13:45Z; this is an estimate. The Workspace server and collector PIDs are recorded in summary.json. Spark logs are /home/yunwei37/kprog-verify/agenerr28-launch.log and /home/yunwei37/kprog-verify/agenerr28/guest.log. The Workspace collector log is /workspaces/kprog-raw/agenerr28/collect.log.

The session ends with these jobs running under the COMMON.md no-wait rule. The measured state-growth cause and any subsequent implementation remain the next step, detailed in result.md.
