# xspill compiler-option closure

Closed 2026-12-04T02:02:48.083404+00:00. This session completes the xspill3 step: record the pending experiments, reuse retained verdicts, and close compiler-option selection with the spill-family handoff. Production changes: 0; newly loaded B: 0; new acceptances: 0.

Source 5906dd48b07480d61ae8406d205ed9d607b1991f; verification source for retained loads 508fd438b146880fc4b7de0b44b8087745cb7257.

Named accepted before -> after for this session:

- x86 Tetragon: 1/3 -> 1/3.
- x86 Tracee: 0/2 -> 0/2.
- arm64 Tracee: 2/5 -> 2/5.

The prior arm64 1/5 -> 2/5 change is retained from aframe32. Full-application totals belong to the coordinator census.

All 80 primary and 30 supplemental measurements are recorded, plus 2 allocator records. No option meets 512 bytes. Detailed frame sizes, comparisons and refusal witnesses are in closeout/README.md. Four x86 selections reuse indexed refusals; five arm64 selections retain their recorded refusals. post-JnVyYp emitted no B: its default packing process was stopped by exact PID after its MIR and bitcode inputs were saved. Its generation interruption is recorded separately from checker refusals. The three pending supplemental measurements finished from those saved inputs.

No production option set qualified to land; wt.sh drop xspill removed the unchanged worktree. No background jobs remain.

Exact next step: xframe source-shape work using spill-origins/README.md, spill-origins/post-Gx6qG2.json.gz, spill-origins/post-JnVyYp.json.gz, spill-origins/post-MtIuQx.json.gz and spill-origins/post-cFmuAG.json.gz. Start with the 0/1 constant, mask-result and pointer-offset value families listed in closeout/README.md. The saved post-JnVyYp inputs and their SHA-256 manifest are under /workspaces/kprog-raw/xspill/closeout/.

Remaining blockers: selected emitted B have out-of-range compiler spill writes; post-JnVyYp has no emitted B. Compiler options have not produced a qualifying candidate. The source P and stock checker are unchanged; no timing run occurred.
