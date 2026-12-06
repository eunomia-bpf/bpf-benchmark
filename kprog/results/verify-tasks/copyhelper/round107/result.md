Copy/fill spill lifetime, round 107

Restored the saved candidate chain in /var/tmp/kprog-worktrees/kprog-copyhelper107 at master 8ddeee1921. Restored commits: 1d7d8d1456, af3005aca1, a81de910ff, 1752248008, 7c3812ac2b. Their original commits are 840ed48215, a488977b81, 3efe1c878d, 8c701e3226, 5852c0ae4d. No candidate has landed this round.

Production candidate ccd11b241e separates disconnected full-width private spill definition webs before frame reuse. Reads join all their reaching definitions; entry-undefined, partial and indirect accesses retain their original storage. The change adds 86 production lines, one freeze-open evidence row, and 102 test lines. Five semantic cases passed: successive lifetimes, branch joins, loop-carried definitions, entry-undefined joins, and partial/address accesses. Tests compare full-width observed values on the named paths.

Measured instruction evidence: the remaining cell327 reloads in bb.3803 and bb.10805 each have six reaching stores, at bb.16, bb.30, bb.209, bb.218, bb.228, and bb.18105, after removing the previously measured private identity roundtrips. Their sole direct R6 consumer is bb.7785, R9 = R6. Its sole direct R9 consumer is bb.21450, R4 = R9. R4 reaches a 64-bit simulated stack-arena store at bb.21452, a 64-bit simulator-cell285 store at bb.21454, and the unsigned full-width comparison against 4095 at bb.21465, through R2 with the existing conditional frame-base addition. The full-width value remains required by those operations. This motivates splitting independent spill lifetimes while preserving those uses.

Retained verdicts: B generated at 5852c0ae4d for post-fg2gAp and post-vGBOlO remains refused with a 520-byte frame; first refusal B364, after 328 processed instructions, at fp-520. Both requests share indexed B digest 1c093c1635cd818ca8c3cc79d37b26eb1a8dc31d187cf43a5754f7ad89083e62. These retained B were not loaded again this round.

Counts before -> after at this checkpoint, retained receipt counts without a census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Background work: probe supervisor PID 399749, generation/probe Python PID 399750; continuation supervisor PID 404599. The probe applies the candidate to retained pre-allocation MIR and measures the resulting frame. Its logs and expected results are /workspaces/kprog-raw/copyhelper107/probe.log, probe.exit, probe-lowering.json, and probe-summary.json. The continuation starts pipeline.sh after a successful probe: generate both requests with this worktree's gen.py, compare with their retained copyhelper105 B using bsame.py, claim each changed B, and load only reserved keys once. Claim retained (0) and busy (3) skip the load. Each actual verdict is indexed. Generation alone has a 6 GB limit; guest loads run outside that limit. Expected output: generation.exit, gen/*/gen.json, loads/*.bsame.txt, loads/*.claim.txt, loads/loads-*.results.json, and pipeline.exit. Expected finish around 03:35-03:45 UTC on 2026-12-06; read the exit files and process state for completion.

Exact next step: read probe-summary.json and the pipeline exit/results, summarize each actual checker log with coordinator/tools/vlog.py, and record the new B verdicts next to the retained ones. When either named request gains, land copyhelper107 with wt.sh land and record the landed hashes. Otherwise preserve the measured frame/cause, save and drop with wt.sh drop. The worktree was created around 03:05 UTC; finish its landing/drop before 05:35 UTC (TTL no later than 06:05 UTC). Scratch under /var/tmp/kprog-tmp/copyhelper107 can be deleted after its consumers finish; raw logs/evidence stay. No further active work is independent of the running measurements.

Frame probe completed successfully at about 03:19 UTC: 520-byte frame, 1 split webs; 0 new storage identifiers for original cell327. Probe PIDs 399749 and 399750 have exited. Pipeline supervisor 404599 has started generation and continues comparison/claim/load automatically. The next step remains reading generation.exit, pipeline.exit and indexed decisions before landing or saving/dropping.
