agenerr173: native interval and scoped byte output implemented; generation pending

Candidate commits (unlanded):
795ed5047b Preserve guarded arm64 remaining-length intervals and byte output lifetimes.
71771409e0 End arm64 interval proofs at calls and address writeback.
b2e44aa532 Read post-indexed native base operands in interval liveness.
Restored prerequisites: 5d4ade2977, 68f07050ba, 991114b1cb, 1ad5d6572b, 722af60221.

Derived w22 [0,16384] at P0x441c/P0x4654/P0x488c from reaching definitions, unsigned carry guards and complete unit-copy loop exits; no modular underflow is narrowed. Local byte probe output begins at its helper write. Other named native registers and NZCV stay intact. 13 focused tests pass. Generated C contains the interval-preserving operation at 36 source-proved sites.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. No new checker verdict yet; 336c922b4a B keeps its refused verdict.

Jobs: generation PID 1672157; continuation PID 1672158; transfer server PID 1669087. Raw /workspaces/kprog-raw/agenerr173/. Expected finish around 15:05 UTC. The continuation compares, checks rounded frames <=512 B, claims and loads a changed B once, collects/indexes its verdict, then lands on acceptance or saves/drops otherwise. Guest uses 16 GiB outside the generation limit; pod address 10.42.1.20.

NEXT: read pipeline-state.json, completion-summary.json, static-frame.json and the worktree action log once present. Summarize the single new checker log with vlog.py; record verdict, processed count and final refusal instruction, mapping it to candidate.c.gz. If refusal remains at the processing limit, the next step is its one diagnostic capture. If landing conflicts, restore the saved candidate commits and resolve the landing without regenerating or reloading the same B. If generation failed, read generation.log and the per-request gen.json, repair that compile error in a fresh task worktree, then continue. Keep all indexed verdicts.
Blocker: the named request has no landed acceptance; the new candidate's generation and first-verdict step remain in progress.
