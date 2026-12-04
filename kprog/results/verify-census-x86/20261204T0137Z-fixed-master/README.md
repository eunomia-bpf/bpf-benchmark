# Fixed-revision x86 census: completed

Completed at 2026-12-04T04:47:07.149519+00:00. All 385 requests use master commit `252f7ed9822c22cf9d1bf84ffff1127d948164e3`. The generation worktree was `/var/tmp/kprog-worktrees/kprog-xcensus18`; after its TTL it was removed. The load continuation used `/var/tmp/kprog-worktrees/kprog-xcensus18load`, whose verification files matched the recorded verification commit byte for byte. Compiler binaries were copied into the original generation worktree at the start and their hashes stayed fixed. Generation used the original worktree's `kprog/verify/gen.py`, six workers, CPUs 8-19, and a 6 GiB virtual-memory limit per generation process. Verification-tool source is `508fd438b146880fc4b7de0b44b8087745cb7257`; `verification-identity.json` names the actual files, binary and kernel.

Current evidence: 225 accepted, 158 refused, 2 generation errors, 0 pending. `counts.tsv` gives every application and its historical landed-source count. The preceding ledger had 234 landed acceptances. `transitions.tsv` lists 1 gains and 10 losses, naming the historical accepted-master commit and this run's declared master commit for each request. Accepted/refused retained equivalents keep their verdict through the shared index; each first load is reserved with `vindex.py claim` and recorded with `add`. `verdicts.tsv` names the latest B comparison, context, generated source and retained log for every request.

Raw generation objects, logs, request contexts and guest output remain under `/workspaces/kprog-raw/xcensus18/`. Compiler scratch remains under `/var/tmp/kprog-tmp/xcensus18/` and each completed generation removes its own intermediates. `generation-identities.jsonl` preserves the source and compiler hashes for every completed generation. `generation-errors.tsv` records the generator's causes. `vlog-summary.tsv` is the one-line checker view; the kernel and stock checker remain unchanged.

## Next step

Next task: investigate the clang MIR-generation SIGSEGV for `post-Sx01ES` and `post-6o79DM`, starting from `generation-error-causes.json`, their `gen_json` and `generation.log`, the matching native/metadata inputs in `requests.tsv`, and generator source at the declared commit. Those two requests have no B verdict. Then use `transitions.tsv` to assign the ten accepted-to-refused requests as compiler-correctness tasks. For a refusal, start with its request row in `verdicts.tsv`, the one-line `vlog-summary.tsv` entry, then the register states and branches around the named B instruction in its retained log. No generation or checker load is repeated for confirmation.
- generation.pid: PID 3353533, state exited, active False.
- generation-worker.pid: PID 3353539, state exited, active False.
- controller.pid: PID 3520167, state exited, active False.
- finish.pid: PID 3520168, state exited, active False.
- guest-launch.pid: PID 3523401, state exited, active False.

Generation errors: `post-Sx01ES` and `post-6o79DM` terminated clang with SIGSEGV (return code -11) while emitting MIR before prologepilog; stderr was empty. Start from `generation-error-causes.json` and the named generation.log files. These requests have no B verdict at the declared source.

Blockers recorded: 2 request rows; see `generation-errors.tsv` and `pending.tsv`.
