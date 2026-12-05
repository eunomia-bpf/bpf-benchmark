# Counted fill across sixteen positions

Named application: x86 Tetragon, fourteen requests sharing post-13aOPX B (xtetlimit2/input-equivalence.json). Before: 0 accepted / 14 refused. Current retained counts: 0 accepted / 14 refused. No census ran.

The completed xtetlimit9 pipeline returned 0. Its B at a2f09aaed080ad9b5998ba8119f433ca50dc1da1 remains refused at B67792 after 16,777,217 processed instructions. Frame: 496 bytes, rounded section sum: 512 bytes. Its durable indexed verdict remains with that B. Raw verdict and log: /workspaces/kprog-raw/xtetlimit9/verdict.json and load/*.log.gz.

The old xtetlimit9 worktree was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit9-20261205T180718Z. A fresh xtetlimit10 worktree restores its range-tag and eight-way loop candidates, then increases partial unrolling to sixteen. The retained measured P 0x2224 fill visits indices 0..15 (xtetlimit9/measured-cause.json). The pragma retains every increasing native byte position and the full unsigned count. It follows design.md step 2: specialize a faithful target-ISA interpreter and give B to the stock checker.

Candidate commits, currently unlanded:
f6e83cc27aad56af119afc95aa21b10b79de53ca Unroll the counted byte fill across sixteen positions
6731057ab304557933ed3da3bfff274dea6d9c3c Partially unroll the counted byte copy and fill loop
3e67fcfe77835a08fd47c8f096e8a39878ecd0f0 Erase fill stack tags once for the written range

Checks: 6,336 actual old/new fill/tag cases matched; 287,776 range-erasure cases passed. The first attempt lacked the temporary check directory; after creating it both checks completed successfully. These checks compile the actual macros with clang-18 -O2 -Werror. The candidate adds one pragma change and one freeze evidence row over the restored candidate.

Generation and conditional first load started at 2026-12-05T18:09:28.721739+00:00, pipeline PID 72084. Expected output around 18:15Z; this is an estimate. Generation alone has the 6 GiB limit; guest loads run outside it. The driver compares against xtetlimit9 using bsame.py, stops on same B or a retained/deferred claim, and records each newly claimed verdict with vindex add. source.json pins the generation source and verification tool.

One diagnostic state capture for the xtetlimit9 B started at 2026-12-05T18:06:35Z, PID 68091, expected output around 18:15Z. It records a diagnostic beside the existing indexed refusal. Expected files: diagnostic/exit, analyze.exit, histogram.json, diagnostic-summary.json and compressed full-state.log.gz. Its runner compresses the full capture when analysis ends.

Next step: inspect /workspaces/kprog-raw/xtetlimit10/{pipeline.exit,gen.exit,comparison.txt,frames.json,claim.json,verdict.json} and diagnostic/{exit,analyze.exit,histogram.json}. If B differs and the first load accepts the named requests, land xtetlimit10 with wt.sh land and record that acceptance. Otherwise map the measured hotspot and preserve the new indexed refusal, then save/drop the candidate before the worktree expires near 21:07Z. Do not reload either retained B. Worktree: /var/tmp/kprog-worktrees/kprog-xtetlimit10. Source to start from: kprog/formal/c/VerifierLoopShaping.h, X86_SIM_L_CALLMEM_FOR, and kprog/x86/x86_sim_local_bpf.h. No further process is started by this receipt.
