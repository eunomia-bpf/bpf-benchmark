# Shared read-tag selector candidate: collected verdicts

B at unlanded candidate `53597ad5d6` is refused for post-3JT6pR, post-7d0EC6 and post-fSeJSO after 16,777,217 processed instructions per request. Post-pzCbRM retains the equivalent post-fSeJSO verdict without a load. The first two refusal sites are B17531; the third is B36279. Counts remain Tetragon 0/17, Tracee 1/6, and the arm64 census reference is 263/349.

The exact generated source line for B17531 identifies native P0x944. A separate diagnostic for this representative is queued with counters covering all 551,252 bytecode slots. First/last-slot counter input passed. The preceding post-fSeJSO histogram remains recorded at its original source commit. The diagnostic adds instruction-visit evidence while retaining the indexed verdicts.

`load-results.json` and `vlog.txt` record the collected verdicts; `first-load-evidence.tar.gz` preserves the three guest outputs and identities. `artifact-identity.json` records source and verification-file identities. `new-instruction-evidence.json` records the source mapping. `result.md` gives the running collection and exact continuation. No production source landed; the predecessor worktree was saved and removed.

Verification tooling commit: c65d03ba6587a59916d4e33853e8757c12664b10 (latest kprog/verify change in candidate 53597ad5d6).
