# Fixed-revision x86 census: in progress

In progress at 2026-12-04T03:32:12.707721+00:00. All 385 requests use master commit `252f7ed9822c22cf9d1bf84ffff1127d948164e3`. The worktree is `/var/tmp/kprog-worktrees/kprog-xcensus18`; compiler binaries were copied from its master build products at the start and their hashes remain fixed. Generation uses that worktree's `kprog/verify/gen.py`, six workers, CPUs 8-19, and a 6 GiB virtual-memory limit per generation process. Verification-tool source is `508fd438b146880fc4b7de0b44b8087745cb7257`; `verification-identity.json` names the actual files, binary and kernel.

Current evidence: 45 accepted, 64 refused, 2 generation errors, 274 pending. `counts.tsv` gives every application and its historical landed-source count. The preceding ledger had 234 landed acceptances. `transitions.tsv` lists 1 gains and 0 losses, naming the historical accepted-master commit and this run's declared master commit for each request. Accepted/refused retained equivalents keep their verdict through the shared index; each first load is reserved with `vindex.py claim` and recorded with `add`. `verdicts.tsv` names the latest B comparison, context, generated source and retained log for every request.

Raw generation objects, logs, request contexts and guest output remain under `/workspaces/kprog-raw/xcensus18/`. Compiler scratch remains under `/var/tmp/kprog-tmp/xcensus18/` and each completed generation removes its own intermediates. `generation-identities.jsonl` preserves the source and compiler hashes for every completed generation. `generation-errors.tsv` records the generator's causes. `vlog-summary.tsv` is the one-line checker view; the kernel and stock checker remain unchanged.

## Next step

Continue the running controller; it prepares comparisons while generation runs, then starts one guest with four parallel per-program loads. Start from `/workspaces/kprog-raw/xcensus18/controller.log`, `progress.json`, `generation.log` and `decisions/`. The running `finish.sh` watcher reports and commits the receipt after the controller ends, and drops the worktree when all requests have observations or generation errors. Read `/workspaces/kprog-raw/xcensus18/finish.log` for its commit hash. If any request remains pending, reconcile its retained claim or generation error from `pending.tsv` and `generation-errors.tsv`, then run `flock /workspaces/kprog-raw/xcensus18/receipt.lock bash /workspaces/kprog-raw/xcensus18/commit-receipt.sh`. The declared source commit stays fixed. Before the 3-hour worktree TTL, preserve the receipt and continue at the same declared source if generation still runs.
- generation.pid: PID 3353533, state exited, active False.
- generation-worker.pid: PID 3353539, state exited, active False.
- controller.pid: PID 3366418, state exited, active False.
- finish.pid: PID 3385891, state S, active True.
Expected finish: 2026-12-04T03:45:00Z (scheduling estimate from 41,799 retained generation-worker seconds across six workers, plus loading; worktree expires around 04:37Z).

The controller stopped with unresolved requests. Start from `/workspaces/kprog-raw/xcensus18/controller.log`, `load-attempts.jsonl`, `vindex-operations.jsonl`, and `pending.tsv`. Reconcile any reserved keys with existing per-program output before authorizing a first load; completed B are retained.

Blockers recorded: 2 request rows; see `generation-errors.tsv` and `pending.tsv`.
