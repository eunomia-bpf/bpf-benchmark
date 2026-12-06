Copy/fill register-count provenance, round 109

Restored the six round-108 candidates in the task worktree at master a9316e20ff. New candidate e671b53ab0 traces an invariant copy length backward through full 32-bit zero-extending or 64-bit register moves, requiring the existing unsigned upper guard on every predecessor path. Partial moves, intervening source writes, unknown entries, calls and signed guards end the proof. It adds no runtime check. It follows the design's faithful interpreter lowering and keeps the existing ordered qword accesses and exit-index reconstruction.

Evidence from the retained ordinary log buffer at ccd11b241e: B67143 and B67160 each occur 119 times and map to P0x22f4, the qword load. Other frequent branches map to P0x22f8, the qword store. P0x22ad compares R14 against 4094 and P0x22b4 leaves the region for a larger value. P0x22e7 moves R14 into R8 before the copy loop. The prior bound proof stopped at that move; the candidate recognizes the loop at P0x22f2 with a 4095 mask. retained-buffer-summary.json and copy-loop-native.json retain the measurements and mapping. These counts cover the retained log buffer; the full diagnostic histogram is pending.

Checks: 11 register-count provenance cases passed; the existing 11 recognition/rendering and 4087 ordered-copy/exit cases passed against the retained proof input; 5 spill-web tests and 8 private-spill identity cases passed. Initial test invocations with missing/wrong input arguments are retained in raw logs; corrected invocations passed.

One diagnostic capture of the retained post-fg2gAp B is running with the documented state_log.c. The first startup attempted a guest-invisible script path and loaded no B; startup logs are preserved. The corrected capture uses the unchanged guest verification script from /workspaces/repository, whose bytes match ccd11b241e. The capture runs separately from the ordinary verdict index. Its script analyzes once and gzips full-state.log after analysis. Existing indexed refusals remain attached to the original B.

The two-request generation pipeline at e671b53ab0 is running with one generation worker on CPUs12-15 and a 6 GB address-space limit on generation only. Each completed request is compared against its round-107 retained object with bsame.py. An unchanged B receives no load. A changed B goes through vindex claim; reserved permits one load, retained and busy skip. Guest loads run outside the generation limit. The pipeline records source identities, frames, comparisons, claim decisions and verdicts beneath /workspaces/kprog-raw/copyhelper109/loads. No candidate frame or verdict has yet been observed in this receipt. No candidate landed.

Retained counts before -> after, without a census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Background work at receipt time:
- Diagnostic PID 422709; started 2026-12-06T03:33:25Z; output /workspaces/kprog-raw/copyhelper109/diagnostic/histogram.json, summary.json, visits.tsv and full-state.log.gz. Estimated finish 03:50 UTC; actual finish is recorded in end.utc.
- Generation/load pipeline PID 426726; output /workspaces/kprog-raw/copyhelper109/generation.exit, pipeline.exit, gen/*/gen.json and loads/*.results.json. Estimated finish 03:50 UTC; the files are authoritative.
- Task worktree /var/tmp/kprog-worktrees/kprog-copyhelper109 remains available to the pipeline and continuation, created around 03:30 UTC; finish and land or save/drop before 06:30 UTC (3-hour TTL).

Exact next step: read diagnostic/analyze.exit and histogram.json, name the most visited instructions, differing state values and P mappings; inspect generation.exit and both load decision/result files, summarize checker logs with vlog.py and record frames and source identities. The pipeline already performs bsame and indexed first loads: do not repeat them. If both named requests gain, land copyhelper109 with wt.sh land, record landed hashes and remove intermediates. If they do not gain, retain the diagnostic evidence and verdicts, save/drop with wt.sh drop, and name the next measured lowering target. If any stage has ended without its required output, correct that specific stage using its recorded claim and preserve the first attempt. No session waits for the running jobs.

Candidate commits (not landed):
- fe17f76289484a12e7b4f33c98996fe619637df7 Lower guarded register-count qword copies with exact iterator indices
- 3b93cde78191e5f39c6bc238621b4f0192a75e25 Require the register copy guard to retain its original entry
- 5d2125e501ea108c88b83abcf41e658c793efa2f Reconstruct the register-count copy exit index from its invariant length
- 1b97058dd52c767f55250c4459dc264ad1ac1fe1 Remove dead private spill identity roundtrips before storage reuse
- fc58297ec5bedbda99f5d51598cdaa6f272b201b Test dead private spill roundtrip removal and register liveness
- 1ecb7a914af479461de850ae0dfcfa2545a416e7 Separate disconnected private spill lifetimes before frame reuse
- e671b53ab033608ccc3afe955659c0056a68cb0f Trace guarded copy lengths through full register moves
