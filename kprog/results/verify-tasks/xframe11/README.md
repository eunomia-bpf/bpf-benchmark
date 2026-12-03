# x86 auxiliary frame candidate and cohort continuation

Snapshot: 2026-12-03T14:21:00.757419+00:00.

Source base: 1761fc7886073147d98a524f8cb5f76782986a5b. Candidate: 6 files changed, 268 insertions(+), 65 deletions(-). Production commits and landings: 0; the named-program gain/no-loss condition is pending. The patch and per-file hashes are retained in /workspaces/kprog-raw/xframe11/candidate.patch and source-state.json.

The cohort contains 60 distinct requests: Tetragon 51, Tracee 9. The fourteen xsleep requests are already members of this cohort. Each row in results.tsv preserves the baseline and current verdict or pending status.

| Application | Before accepted/refused/generation error | Current accepted/refused/generation error/pending | Generated B |
|---|---:|---:|---:|
| tetragon | 0/50/1 | 0/0/0/51 | 0 |
| tracee | 0/9/0 | 0/0/0/9 | 6 |

New stock-checker loads: 0; identical-B verdicts retained: 0. Each completed comparison is in bsame.jsonl; its final phase runs after generation finishes. Changed B are then loaded once each in one 3 GiB guest with two concurrent individual loads. Two generation workers each have a 2 GiB virtual-memory cap on CPUs 8-19. Generation and the guest run sequentially.

Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9; tree: 4bab618b8750593eaf1f2ca06a03853834558849. The watcher records the actual shared verification-tool identity before and after every guest batch in load-batches.jsonl.

The predecessor is saved at /workspaces/kprog-raw/worktrees-saved/kprog-xframe10-20261203T132838Z. The requested PID 1990972 had already ended. The remaining inherited generation and watcher descendants were stopped by exact PID after saving their inputs and source. predecessor-comparison.tsv records all 60 baseline/predecessor rows. Its 58 completed loads contain Tetragon 0 accepted / 50 refused and Tracee 0 / 8. First refusals: Tetragon 34 stack writes and 16 map-range errors; Tracee 8 stack writes. The 16 map-range cases include the fourteen xsleep requests.

Pass 3 now collects spill uses once and packs all scalar slot pairs in one traversal of the machine CFG. The prior implementation collected uses by scanning the complete body for every slot and rebuilt the CFG for every pair. The reaching-width candidate is adapted to the current shared pass layout. Eligible full-width MOV/PUSH auxiliary saves with no reaching consumer are omitted while raw writes and tag erasure remain. The auxiliary metadata bit is masked before decoding source shifts and PUSH source forms.

Checks passed: five reaching-width cases; batched two-pair packing; full-width omission restricted to eligible native instructions; native byte/full-width/PUSH raw values, tag erasure and a live representative sharing the same physical cell. No repository test scaffolding was added. checks.log records these checks.

The first local generation attempt exposed a source-shift metadata conflict in the native execution check. Its generated objects and generation receipts remain in attempt-1/ and were never loaded. The corrected candidate passes the execution check and is the source of the current gen/ batch. A generator-managed retry caused by a changed shared compiler tool remains in the affected request's attempt-1/ directory. Each attempt retains its own receipt.

frame-extents.tsv records maximum direct r10-relative memory offsets from emitted instruction bytes. These are static object observations; checker verdicts are recorded separately in results.tsv. The retained post-cFmuAG diagnosis identifies indexed private-stack reads with unknown offsets that keep 47 auxiliary words live. native-accesses.json and native-layout-tagged.txt preserve the instruction and incoming alias evidence.

Running roots: generation shell 2199834; comparison/load watcher 2227291. processes.txt records their current descendants. Worktree /var/tmp/kprog-worktrees/kprog-xframe11 was created 2026-12-03T13:28:38Z and reaches its 3 h deadline at 16:28:38Z. Expected whole-batch completion is approximately 16:30Z, an estimate from the retained request durations; the next session must inspect progress and preserve the candidate before the worktree deadline.

Next step: preserve the current source and processes. Poll generation.log, guest.log, generation.exit and load.exit under /workspaces/kprog-raw/xframe11/. The watcher performs final bsame.py comparisons, retains identical-B verdicts and loads each changed B once. Run summarize.py after verdicts arrive, read verifier-summary.tsv first, and inspect a few dozen register/branch lines around each newly relevant refusal. Start source work from kprog/verifier_shaping.py and kprog/x86/micro-prog/x86_abi.py; native-accesses.json names the indexed-read cases. Commit production with plain git commit in this worktree and use wt.sh land xframe11 only after the named programs gain with no accepted losses among them. Otherwise preserve the candidate through wt.sh drop and commit the final verdict receipt.

Remaining work: generation, final comparisons, individual checker verdicts and the gain/no-loss landing decision. No external access blocker is recorded.
