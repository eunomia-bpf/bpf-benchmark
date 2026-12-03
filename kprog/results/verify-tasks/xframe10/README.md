# x86 auxiliary frame cohort progress

Snapshot: 2026-12-03T11:29:44.377885+00:00.

The saved reaching-width candidate is adapted to the current shared shaping layout. Auxiliary read refinement and coloring reside in pass 3 in kprog/verifier_shaping.py; the existing x86 tag macros reside in kprog/verifier_range_shaping.h. Six production files currently have 214 additions and 31 deletions in the task worktree. Production commits and landings: 0.

Source base: 29b41bb784626054803b705ae1f2e9c88452a03f. Source hashes and the complete candidate patch digest are in source-state.json. The patch is retained at /workspaces/kprog-raw/xframe10/candidate.patch.

Verification tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9; tree: 4bab618b8750593eaf1f2ca06a03853834558849. Each actual load batch records its before/after tool identity in /workspaces/kprog-raw/xframe10/load-batches.jsonl.

| Application | Before accepted/refused/generation error | Candidate accepted/refused/generation error/pending | Generated |
|---|---:|---:|---:|
| tetragon | 0/50/1 | 0/0/0/51 | 0 |
| tracee | 0/9/0 | 0/5/0/4 | 5 |

New stock-checker loads: 5; identical-B verdicts retained: 0. Per-request before/after records are in results.tsv. The master cohort remains Tetragon 0 accepted / 50 refused / 1 generation error, Tracee 0 / 9 / 0.

Five reaching-width cases passed. The native execution check passed for the raw byte store, auxiliary tag erasure, and a live representative sharing the same auxiliary cell. The first integration attempt recorded 40 generation-error receipts with a missing kills field in terminal x86 CFG nodes; those receipts remain in /workspaces/kprog-raw/xframe10/migration-attempt-1/. The candidate now uses the saved candidate's empty kill-set default. The current generation is a separate run.

The retained post-039emL candidate from xframe8 was refused at B3860 (scalar helper argument), processed 2093 instructions, stack 464. The current batch generates that request after the other 59, compares the B with bsame.py and retains that verdict if the checker-relevant contents match.

The generation shell PID is 1944267, generator PID 1944270, and load watcher PID 1946370. Six generation workers use host CPUs 8-19 with a 4 GiB per-process virtual memory limit. The load watcher compares every generated B with its retained B and submits changed programs to one 3 GiB guest at a time, with two concurrent individual loads.

The worktree is /var/tmp/kprog-worktrees/kprog-xframe10, created 2026-12-03T11:18:48Z; the 3 h reaper deadline is 2026-12-03T14:18:48Z. Logs, generated B, comparison records, and receipts live under /workspaces/kprog-raw/xframe10/.

Next step: preserve the current source identity and existing processes. Poll generation.log, guest.log, generation.exit, control-generation.exit and load.exit. Run python3 /workspaces/kprog-raw/xframe10/summarize.py after new verdicts arrive. Start from verifier-summary.tsv; inspect a short register/branch excerpt only for a refusal requiring diagnosis. After the entire cohort finishes, assess the per-request gains and accepted losses, commit production in the task worktree with a message naming the applicable sentence in kprog/docs/design.md, and use wt.sh land xframe10 only when the task's gain/no-loss condition holds. Otherwise retain the diagnosis and use wt.sh drop xframe10. Update the receipt with the final per-application counts.

Remaining dependency: generation and first loads are still running. The full cohort result and landing decision are pending.
