# Exact continuation

Candidate 205af34bb18552d3c48677675666d90e902d2e24: Pack arm64 stack tags while isolating copy destination. Previous candidates in the same worktree: 19ceb00a9639e72c016cad0be15228467f2c405f and 44d4b3c3204c01e5599a9bbba84889d6e7885612. No new indexed verdicts. Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6.

Driver PID 155001; exact child process identities are in jobs-snapshot.json, captured 2026-12-05T19:50:06.690259+00:00. Expected finish 2026-12-05 20:05 UTC is an estimate. Output files: /workspaces/kprog-raw/arange66/generation.log, generation-exit.txt, comparison.log, comparison-exit.txt, candidate-comparison.json and pipeline.done. The session ends under the no-wait rule while generation is running.

First inspect pipeline.done, the exit files and candidate-comparison.json. The new candidate has not yet been measured. For each generated B compare against its most recent retained B with bsame.py (compare.py does this); inspect frame_fits and rounded_chain. Do not load a chain over 512. The previous candidate's measured chain was 672; previous-frame-evidence.json records its exact deepest accesses. If a new frame still exceeds 512, continue frame reduction from this measured layout, including the scalar-only spill method in /workspaces/kprog-raw/atetframe33/map_ext.py and provenance.py when needed. Do not infer a checker verdict from a frame measurement.

For eligible different objects only, /workspaces/kprog-raw/arange66/prepare.py stops on bsame same or retained lookup and packages only vindex claim exit 1 (reserved); exit 0 retained, exit 2 error, exit 3 busy. No claims have been made. collect.py performs vindex add after the first actual load; retain each verdict. prepare.py uses the arange64 worktree's exact verification tools and arange66 archive paths. load-server.py uses port 19466 and has not started.

The established Spark1 worker is /home/yunwei37/kprog-verify/arange60/load.py. Before a first eligible load, copy/adapt it to arange66 and port 19466, including any embedded arange64 generation archive path, with fresh result directories. Use Windows OpenSSH for Spark transfer. Never apply the generation ulimit to a guest load.

Continue in /var/tmp/kprog-worktrees/kprog-arange64 and use wt.sh land arange64 only after named-request improvement, then regenerate the other nineteen still-refused requests. Otherwise continue the new first refusal, or save/drop with wt.sh drop arange64. This worktree was created 2026-12-05 19:02 UTC and must be saved/dropped before its three-hour TTL, 22:02 UTC. If the active step needs a replacement worktree, create arange66 through wt.sh, preserve these candidate commits, and update all pipeline paths before starting it. Do not drop a worktree while its generation uses it.

Production patch and commits are also preserved in /workspaces/kprog-raw/arange66/candidates/. Candidate commit objects remain in the shared repository object store. Receipt commits use coordinator/csub/commit.sh.
