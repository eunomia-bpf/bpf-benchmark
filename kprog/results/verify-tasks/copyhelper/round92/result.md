Copy/fill scalar storage, round 92

Consumed round91's finished driver outputs. Candidate 85d65604e7 received an indexed refusal for post-fg2gAp at B128664: an eight-byte write at fp-520, processed 212203 instructions, stack limit 512 bytes. post-vGBOlO reused that same indexed refusal without another load. No retained acceptance was regenerated or loaded.

Three production commits remain in task worktree copyhelper91:
- 82152e4f11 Preserve scalar widths until frame packing (7 production lines added, 4 removed; one freeze-opening row).
- 16d7ee8316 Split scalar exit storage before full-width joins (44 production lines added, 1 removed; one freeze-opening row).
- e75b190f73 Process scalar boundary splits iteratively (11 production lines added, 2 removed).

At 82152e4f11 the selected MIR frame measures 520 bytes, compared with round91's 528 bytes. Storage coloring preserves four-byte cells until packing, and the later reuse pass retains cross-width reuse. Five scalar-region cases, four storage-color cases, and four exit-boundary assertions pass.

The block195101 post-increment definition reaches the clean exit read at block194179, then later mixed reads at blocks195291,196392,196398,196702,196708,197260,197261 and197264. Block197260 joins 49 reaching stores. The boundary transformation redirects only locally proven zero-upper-half definitions, requires that every path to another original-cell read crosses the boundary or another store, and reconstructs the original full-width cell from the loaded register at the boundary. A bypass-path unit case preserves the unsplit original storage. Iterative analysis releases each graph before processing the next split.

Retained counts (before -> after; candidate is not landed): named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. These are the predecessor receipt's retained counts, not a new census.

Pending at handoff: frame measurement PID 137411 and pipeline PID 137830. Expected finish 2026-12-06T00:15Z. Measurement output: /workspaces/kprog-raw/copyhelper92/frame-diagnostic.json and iterative-measure.log. The pipeline then generates both requests with the generation-only 6 GB limit; its guest loads run outside that limit. It compares each generated B with round91 using bsame, stops for same or retained/busy claims, and loads only a newly reserved B once, then records its verdict. Outputs: gen-x86/, candidate-generation.log, load-decisions-*.json, load-*.log, loads-*.results.json and pipeline.exit under /workspaces/kprog-raw/copyhelper92/.

Exact next step: consume frame-diagnostic.json and pipeline.exit, summarize the first new checker refusal with vlog.py, and read indexed verdicts without reloading. If a named request gains, land with wt.sh land copyhelper91. Otherwise record the final frame and instruction, save/drop copyhelper91, and target the next measured frame contributor. Keep the boundary split only with its measured candidate evidence. Worktree removal deadline 2026-12-06T02:28Z. Remove /var/tmp/kprog-tmp compiler intermediates after their measurement/generation step ends; raw output stays. Blocker currently measured: the width-only frame is 520 bytes; final candidate verdicts are pending.
