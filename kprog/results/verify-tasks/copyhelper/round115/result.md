Copy/fill byte-copy dispatch, round 115

Predecessor source ab3735743b43379d1df2343457a3fe86f00757dd completed both generations and the indexed load pipeline successfully. Its observed-width spill layout has a 512-byte post-layout machine frame and 504-byte object/checker frame. Both named objects differ from round113. post-fg2gAp was reserved and loaded once: refused at B79128 after 16,777,217 processed instructions, at the processing limit. Its nearest BTF source is the P0x42fe conditional transfer. post-vGBOlO reused that indexed refusal without a load. Shared index key: 0092a73e14f1755fb7adf2fb8f66d4addda42e8af7674d2e3e709daec915ff42. No claim or load was repeated in this session. predecessor-evidence.json keeps object/source identities, frames, comparisons and instruction evidence.

The retained round109 diagnostic at ccd11b241e measured the later byte tail: P0x4468/P0x446c load/store branches had 969 retained visits each, with the P0x446f continuation at 1,090 visits. That measurement remains attached to its source and B. It names the next lowering target specified by this task.

Candidate production commit 6d07f2cd7e shares the existing map-value dispatch across an adjacent decoded byte load/store pair after a 32-bit self move. It preserves the ordered load, zero-extended destination register, store, flags and fallback instructions. Recognition excludes entry into the store, altered addressing, changed register lanes and locked accesses. Source/destination bases cannot be the loaded register or index. The selected map-value case performs the same byte accesses as the existing memory macros; other domains execute the retained instructions. The design sentence is “用一个目标 ISA 的忠实解释器 I(不插任何检查的纯翻译器)”. Production changes: 50 shaping lines, five generator lines and three freeze-record lines (57 additions, one deletion). Nothing has landed.

Candidate test commit ffc1b6627c adds 64 test lines. Eleven recognition cases and 384 emitted-code cases passed, including overlapping accesses, zero-extension and scalar fallback. Logs: unit.log and unit-final.log. The generation source is clean candidate ffc1b6627c9f1de3cf55998bc6481b833046acf1, on the retained copyhelper111 worktree. Earlier observed-width candidates 61e58101f0 and ab3735743b remain in that candidate chain.

Active detached pipeline PID 588841 started about 2026-12-06T06:08 UTC. It generates post-fg2gAp then post-vGBOlO with one process under 6 GB on CPUs12-15; each generation is followed by comparison with round114 and the indexed first-load protocol. Guest loads use CPUs8-11 outside the generation limit. Reserved permits one load and add; retained/busy stop. Expected finish approximately 2026-12-06T06:25 UTC. Output: /workspaces/kprog-raw/copyhelper115/generation-0/1.log and .exit, load-0/1.log and .exit, pipeline.exit, gen/, loads/. pipeline.log is the driver log. Compiler products: /var/tmp/kprog-tmp/copyhelper115/. This session ends under the no-waiting rule while generation is active.

Retained counts before -> after (no new candidate verdict or census refresh):
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Exact next step: after PID 588841 exits, read pipeline.exit, both generation exits, frame files, comparison files and indexed load decisions/results. Summarize the actual checker log with vlog.py; do not repeat a claim or load. If a named request gains, land the full candidate chain using bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land copyhelper111 and record landed source and counts. The relevant shaping and generator freeze rows are open through 2026-12-07 with the measured byte-tail evidence. If the candidate remains refused, map its first refusal and record the measured next instruction; keep each earlier verdict with its object. Save/drop copyhelper111 when the continuation ends without gain. Its deadline is 2026-12-06T07:05 UTC. Preserve the worktree unchanged while this pipeline runs.

Finished round114 generation and width-probe compiler products were removed; cleanup.json records their paths. Objects, logs, summaries and compressed diagnostic machine representations remain on persistent storage. The early round114 probe products remain for its retained diagnostic summary.

Blocker: the new candidate frame and indexed verdicts are still being produced. No other blocker was observed.
