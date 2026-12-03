# Auxiliary-frame continuation and generation profiling

Snapshot: 2026-12-03T16:14:51.289442+00:00.

The candidate is committed in /var/tmp/kprog-worktrees/kprog-xframe12 and has not landed. Candidate commits and format patches are retained under /workspaces/kprog-raw/xframe12/commits/. The named cohort has 60 requests.

- a79e10f1a5f6a92714db61ecc092aab376ded413 Reuse machine-frame parsing patterns during verifier shaping
- fdc01d865f85156f5fcfb1fcc409fc3765e55a28 Reduce auxiliary saved-value lifetimes and batch scalar frame packing

| Application | Before accepted/refused/generation error | Current accepted/refused/generation error/pending | Generated B |
|---|---:|---:|---:|---:|
| tetragon | 0/50/1 | 0/11/9/31 | 11 |
| tracee | 0/9/0 | 0/6/2/1 | 6 |

Completed stock-checker loads: 17; identical-B retained verdicts: 0. Each generated object is compared by bsame before loading. Each changed B is loaded once. verifier-summary.tsv gives each first refusal, B index, processed count and stack depth. results.tsv keeps each baseline and current result. The first batch used verification-tool commit 2bd897813666ac8b475ef08c9d874681cc8c03e8, tree 4e6f7d2c60fdf6a0a61a16d28b57414745bc4d3f; load-batches.jsonl records before/after identities for each batch.

The first thirteen loads refused: post-6o79DM and post-FTyIru reached 16,777,217 processed instructions with 488-byte stack depth; the remaining eleven first refused a stack write. All refusals remain recorded.

post-JnVyYp completed isolated generation in 483.6 s, reached llc after MIR shaping, and exceeded its configured 4,096-byte BPF stack limit. It produced no B to load. The two prior same-directory FileNotFoundError attempts remain separately recorded under race-history.

post-DNdLhD failed during pre-PEI MIR output with LLVM ERROR: out of memory / Allocation failed, under the inherited 2 GiB process virtual-memory cap. generation-errors.tsv records every completed generation failure by request, stage and log. These are generation failures, separate from stock-checker refusals.

The initial in-progress post-EFJCpH and post-FSFcR6 completed their receipts before the old generation/watcher tree was ended by exact PID. retired-processes.json records that tree. The old worktree was dropped at 15:30Z and saved at /workspaces/kprog-raw/worktrees-saved/kprog-xframe11-20261203T153010Z. gen/ links to the retained /workspaces/kprog-raw/xframe11/gen directory; completed objects and receipts are preserved.

stage-samples.json samples the two handoff requests. Observed intervals for post-EFJCpH: pre-PEI at least 205.2 s, Python shaping 30.1 s, llc 60.1 s; total generation 751.7 s. post-FSFcR6: packet-bounds at least 60.1 s and pre-PEI at least 135.1 s before the generation error; total generation 502.3 s. Samples have a five-second interval and began after generation started.

frame-extents.tsv records maximum direct negative r10-relative memory offsets from emitted B. These object observations are separate from checker-reported stack depth.

The captured post-EFJCpH MIR has 162,716,631 bytes and 264,322 machine blocks. Python profiling identifies repeated machine-block parsing and scalar-store regular-expression calls. The optimization reuses the patterns and matches block headers only on header lines. It adds six net production lines after the carried candidate.

| Request | Profile before seconds | Profile after seconds | MIR comparison |
|---|---:|---:|---|
| post-EFJCpH | 68.685 | 41.622 | Byte-identical |
| post-Gx6qG2 | 12.842 | 11.784 | Byte-identical |

The post-EFJCpH optimized MIR was compiled to B and bsame reported same df81ab99e67e23dd25ddfe7b70c83c6ba3177344286f0d7793a2ec651a7f83e6. That identical B retained its completed checker verdict and was not loaded again. The two MIR comparisons and existing reaching-width, scalar-pair packing and native storage checks passed; validate.log records them. The remaining completed requests have not been regenerated solely for this parsing optimization.

The original two-worker generator drained post-L1KxCk and post-LcbOEZ and ended. The current continuation uses one worker with a 3.5 GiB per-process virtual-memory limit. Compilation and a 3 GiB guest with two individual loads run in separate phases; two pending requests form each batch. Two generation processes overlapped on the same scratch path during continuation. The later generator and its waiting wrapper were ended by exact PID; duplicate-ended.json records them. post-JnVyYp recorded FileNotFoundError for its removed generated directory. Both directory-collision receipts are retained under race-history; the later recovery runs in isolation. The compiler address-space limit applies only to compiler subprocesses, not to the guest. original-drained.json and isolation-recovery.json record the transition when it completes.

Current worktree creation: 2026-12-03T15:20:54.206992+00:00; three-hour expiry: 2026-12-03T18:20:54.206992+00:00. Running roots are [2568804]; processes.txt records descendants. Approximate whole-cohort completion is 21:00Z from the retained request durations; another worktree continuation is needed before expiry if generation remains active.

Exact next step: poll driver-004.log, generation-*.log, generation-batches.jsonl and load-batches.jsonl; run summarize.py as new verdicts arrive. Read verifier-summary.tsv first. Continue existing driver PID 2568804. Complete the remaining named generations, comparisons and one load per changed B. The parsing optimization has two captured MIR equivalence checks and one completed B comparison; the remaining finished-request equivalence checks are pending. Then use the named-program gain/no-accepted-loss condition to decide wt.sh land xframe12. No accepted program is present in the completed batch, so the frame-reduction landing remains pending. For further frame work start with kprog/verifier_shaping.py, kprog/x86/micro-prog/x86_abi.py, /workspaces/kprog-raw/xframe11/native-accesses.json and native-layout-tagged.txt. The current generation errors include pre-PEI memory failures and the post-JnVyYp llc stack-limit error.
