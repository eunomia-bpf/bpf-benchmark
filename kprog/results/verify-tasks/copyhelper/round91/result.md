Copy/fill scalar spill regions, round 91

Restored the twelve-commit chain in task worktree copyhelper91. Restored HEAD 9d300de4a2 generates the same B as retained candidate 9ad1a60378 (digest 91a22a1162ca042a41b477eb18343e2ad76435ff41b2aa9695cd18a4b740ba4c), so it receives zero additional loads and keeps its recorded refusal. New candidate 85d65604e7, Separate zero-extended spill regions before frame reuse, is committed in the task worktree and has not landed.

P0x458b block 194180 saves ((position << 3) & 4088) from R6 into stack.358. Its sole reached load is block 195101, which increments the value by eight and saves it again. P0x4752 block 197547 does the same from R8 into stack.357, with its sole reached load at block 198468. Each load is reached exclusively by its named store. The loop-exit reads at blocks 194179 and 197546 are reached by the zero initializer and the incremented latch store. Full instruction and definition evidence is under /workspaces/kprog-raw/copyhelper91/.

Candidate 85d65604e7 separates connected reaching-definition webs whose stores prove zero upper halves. Five unit cases pass, covering disjoint widths, mixed definitions, an entry-undefined join, and the exact 32-bit identity operation. On the retained final-layout MIR it narrows 23 regions; the compiled frame stays 528 bytes. stack.357's narrowed cells 382, 383 and 384 all coalesce back into eight-byte stack.357; stack.358's narrowed cell 385 coalesces back into stack.358. The loop-exit web of stack.358 connects 49 stores and 19 reads, including 39 stores without a local zero-upper-half proof. The original 65-cell live set and 66 storage colors remain the predecessor's measurement, rather than a new census result.

Retained application and cohort acceptances:

| Application/cohort | Before | After |
| --- | --- | --- |
| Named x86 Tetragon | 0/2 | 0/2 |
| copy/fill cohort | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

Candidate generation and first-load decisions are running: PID 120370 generates both named requests under the per-generation 6 GB limit; PID 120811 compares each output with the retained round89 B, stops for bsame same or retained/busy index claims, loads only a reserved different B, and indexes the resulting verdict. The guest process runs outside the generation memory limit. Both requests share one content-keyed compiler cache. Expected finish is 2026-12-05T23:55Z. Outputs: /workspaces/kprog-raw/copyhelper91/gen-x86/, candidate-generation.log, load-0.log, load-1.log, load-driver.exit and load-decisions-*.json. pending-processes.json records the paths and source commit. No claim or new stock-checker verdict existed when this receipt was written.

Exact next step: consume these pending outputs first, summarize any new refusal with vlog.py, and preserve the indexed verdicts without another load. Land with wt.sh land copyhelper91 only if a named request gains; otherwise save and drop the worktree with wt.sh drop copyhelper91. The next compiler step is to keep the proven four-byte induction regions narrow through storage reuse and isolate the loop-carried post-increment value from its later full-width join, restoring the full-width value at the loop exit where needed. Measure that selected MIR frame before generating another B. Worktree removal deadline: 2026-12-06T02:28Z. Compiler intermediates remain only while the pending generation and evidence step need them; remove them after consumption. Blocker: the measured 528-byte frame.
