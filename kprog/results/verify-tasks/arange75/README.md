# Arm64 range diagnostic submission

Submitted the single requested state diagnostic for post-3JT6pR at source ac770445f014da60c78ac4fdb606ef88033d219a through the Spark1 relay, using the agenerr21 capture path, a fresh directory and port, and a 16 GiB guest. The script checks every retained input manifest member before loading the indexed B for diagnostic capture. The indexed verdict remains refused; this task adds no ordinary verdict load.

The capture is running. submission.json records its artifact identity, PIDs, output paths and estimated finish. result.md gives the exact continuation. The six restored candidate commits are saved and the task worktree has been removed. No production change landed.

| Application | Before accepted / total | After accepted / total |
| --- | --- | --- |
| Tetragon | 0 / 15 | 0 / 15 |
| Tracee | 0 / 6 | 0 / 6 |

Source-map preparation checked 217 sampled BTF locations: 216 source locations matched the restored rendering and one had no source location. P-locations.json.gz retains the 4,411 source-operation locations needed by the analysis. analyze.py reports captured-buffer visit counts, explicit predecessor edges and consecutive instruction edges validated against the displayed static successors, state-value differences and P mappings. The full capture and all run logs remain under /workspaces/kprog-raw/arange75/ and the remote directory named in submission.json.
