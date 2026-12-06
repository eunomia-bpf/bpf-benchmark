# Arm64 release-loop state diagnostic

The retained `post-3JT6pR` bytecode at `eaf526ff58727eeb7e8abb8d35c2873a2c442f69` has an indexed processing-limit refusal at B149798. Its instruction mapping places B149798-B149804 in native P0xb64's release initialization loop, with 176 independent byte inputs. The companion `post-7d0EC6` retains its own refusal at the same instruction. Both ordinary checker runs processed 16,777,217 instructions against the 16,777,216 limit.

This session launched the authorized single state diagnostic on Spark1 using the retained object, fresh directory `/home/yunwei37/kprog-verify/arange90-diagnostic`, a 16 GiB guest, and port 19590. The diagnostic follows the agenerr21 capture path, validates transferred member hashes, preserves executable modes, and retains the prior indexed verdict. The capture runs as PID 1787147. The Workspace transfer server is PID 136805. Expected completion is within 5-10 minutes after dispatch at approximately 23:59Z. The server analyzes an uploaded capture automatically; the analyzer records instruction visits and distinct register/stack dimensions at the most visited instructions and B149791-B149805.

The eleven saved production commits were restored cleanly. `restoration-identity.json` confirms that all five production source files exactly match the retained candidate. The restored stack was saved and the task worktree removed after launch, with its location recorded in `/workspaces/kprog-raw/arange90/worktree-finalize.log`. This session made no new lowering change, regeneration, ordinary load, indexed-verdict update or production landing.

| Application | Before | After |
| --- | ---: | ---: |
| Tetragon named cohort | 0/15 | 0/15 |
| Tracee named cohort | 0/6 | 0/6 |
| Two representatives | 0/2 | 0/2 |

Raw output remains at `/workspaces/kprog-raw/arange90/`. The expected archive is `arange90-diagnostic-result.tar.gz`; analysis produces `histogram.json`, `instruction-visits.tsv`, `analysis.log` and `analysis.done`. The exact continuation and pending-job paths are in `result.md`. The current blocker is the running diagnostic capture. Stop the transfer server only after upload; inspect the completed histogram before making a measured representation change.
