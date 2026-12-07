# Source regions before frontend expansion

The candidate is committed in the task worktree at `b59cee7895`. Production changes are unlanded; the corrected `post-5VMIVk` generation runs as PID 850479. `result.md` gives exact paths, continuation commands and the worktree deadline.

All 47 preliminary fragments compile at 143,180–542,464 KiB peak RSS. The fragment containing native PC `0x5a0c` compiles at 331,540 KiB. The first full attempt completed per-region expansion and optimization, linking at 1,692,128 KiB and inlining at 3,111,680 KiB. `instruction-evidence.json` and `first-attempt-summary.json` bind these measurements to the native instruction and stages. That attempt stopped during the established LLVM region pass; the corrected candidate preserves the entry section, removes temporary frontend functions and retains one canonical stack map.

The focused fixture matches 4,096 executions across pointer cells, shared globals, backward edges, returns and cleanup scopes. Its BPF output retains BTF, source line records, the entry section and one stack map. Ten recorded inner-map shapes were recovered from the compressed application log, with provenance recorded.

There is no complete request B, request-level frame measurement, comparison, claim, load, or new verdict at receipt time. The exact request has zero indexed records. The other 19 manifest requests were not generated. The unchanged inherited application counts are in `counts.tsv`. The current generation and its future verdict remain pending; snapshot metrics name only completed processes.

`evidence.tar.gz` retains scripts and log snapshots. Live raw logs remain under `/workspaces/kprog-raw/aframe271/`. The next step reads the running job's existing output, measures its rounded call chains, compares and claims, and loads a reserved changed B once in a 16 GiB Spark guest. A named acceptance permits landing. All earlier B keep their recorded verdicts.
