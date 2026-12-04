# X86 census partial closeout

Pinned generation source: 088a5fa7fd280fcc50f8f5aee4372c2ef6f48bad. Verification-tool source: 508fd438b146880fc4b7de0b44b8087745cb7257.
Retained accepted requests: 280/385. Refresh: 105 requests. Accepted after refresh: 281/385.
Final refresh verdicts: 21 (1 accepted, 20 refused). Pending: 84 (10 generated awaiting first load, 74 awaiting completed generation).
Existing first-load reservations: 6; durable verdict additions: 6. This closeout performed zero generations and zero loads.

Per-application accepted/total before -> after:
- bcc: 25/25 -> 25/25.
- cilium: 59/64 -> 59/64.
- katran: 1/1 -> 1/1.
- otel: 12/14 -> 12/14.
- tetragon: 65/116 -> 66/116.
- tracee: 118/165 -> 118/165.

Production changes: zero. decided.tsv lists every final refresh verdict, its generated source commit, B, stock-checker log and first refusal. verdicts.tsv includes the retained acceptances and every pending request. pending.tsv names all 84 undecided requests at 088a5fa7fd.
The added acceptance is Tetragon post-M2bWTw, retained by the shared B/context index. Recorded acceptances remain associated with their original B and source; baseline-accepted.json.gz preserves their evidence. source_diff and source_evidence retain generation identities where an earlier acceptance used a materialized source patch.

All 20 census processes in xcensus20-stop.json were stopped by exact PID, including generator descendants, controllers and closeout watcher 3845902. No loads were in flight. The worktree was dropped at 10:22:38Z, before its 10:49:21Z TTL; worktree-cleanup.log preserves the save and removal receipt. Raw outputs, generated B, contexts and checker logs remain under /workspaces/kprog-raw/xcensus19. No census process remains running; no expected background finish is pending.

Next step: start from pending.tsv, requests.tsv, verification-identity.json and /workspaces/kprog-raw/xcensus19/load.py. Continue only the 84 pending requests. For the 10 pending-load requests, retain their existing B and contexts; compare with the latest retained B and consult the shared claim index before the first load. The old load.py binds W to the removed worktree; bind a fresh authorized task worktree to the intended verifier revision before using its launcher. Generate the other 74 requests in a fresh task worktree with its own pinned source, compare each resulting B with the most recent retained B and load each different unclaimed B once. Preserve all existing verdicts and claims. The 20 refused requests remain in remaining-groups.tsv for separate compiler tasks.

Blocker for completing all 105 refresh decisions: generation remained incomplete at closeout; 74 requests have no completed generation and 10 generated requests await their first load. The partial-closeout step is complete.

Selection history: 277 retained requests were initially extracted and 108 queued. Alias and indexed-master records supplied eight acceptances; five candidate-only xctxtr4 requests were excluded from landed counts and added to generation. The final baseline is 280 retained acceptances and 105 refresh requests. selection-history.json and candidate-only-exclusions.json preserve the correction. Eight requests queued outside the final refresh set contributed no new load.
