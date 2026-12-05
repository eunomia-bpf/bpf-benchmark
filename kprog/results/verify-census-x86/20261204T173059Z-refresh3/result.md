X86 census refresh 3: completed.

Snapshot 2026-12-05T05:17:36.422757+00:00. Generation and verification source: 097e76006ed21e10c3b76f78ca92cbb52e37eb9d.
All 79 cohort requests have verdicts: 10 accepted and 69 refused. All 385 application requests have retained observations; 296 are accepted.
Previous census accepted 286/385; retained landed gains 6; refresh gains 4. Generation completed for 73 request associations in 45 exact-input groups. First-load attempts: 38, with unique request keys.

Accepted/total before -> after:
- bcc: 25/25 -> 25/25.
- cilium: 59/64 -> 59/64.
- katran: 1/1 -> 1/1.
- otel: 12/14 -> 12/14.
- tetragon: 66/116 -> 68/116.
- tracee: 123/165 -> 131/165.

post-iHEGcn completed generation at 2026-12-04T19:48:09Z before the restart. Its B at 097e76006e received one indexed refusal at 2026-12-04T19:48:17.897032+00:00: B366, invalid write to stack R10 off=-536 size=8; processed=328. The prior and current B differ; the current B matches the indexed B. Closure reused this verdict with zero regeneration and zero loads.
The prior receipt snapshot at 19:39Z preceded this completed verdict. reconciliation.json binds the completion to its B, context, index entry and raw checker log. Raw generation, comparison, claim, add and load records remain under /workspaces/kprog-raw/xcensus22/.

Production changes: zero. Existing acceptances remain retained. No timing run occurred. verdicts.tsv covers all 385 requests; cohort.tsv and decided.tsv cover all 79 cohort requests; pending.tsv contains its header only. remaining-groups.tsv records the 89 remaining refusals by application and first refusal.
Retained candidate-to-master source mappings: copyhelper round15 maps 5b5e1ac7e0 to d330300223; round16 maps 95dcd158c5 to 29f87edfb9. The indexed post-XPJ8Pg acceptance uses ancestor cf4b3148cb. Source evidence and logs are named per request.

Runtime: no generation or load remains active for this census. No worktree was needed for this receipt reconciliation. The xcensus22 worktree is absent; git worktree prune removes any stale administrative entry. Historical PID files copied with the receipt describe the earlier run. The controller-end marker was absent; completion is established from the 79 decisions and retained index records.

Exact next step: dispatch an individual compiler task for a remaining group in remaining-groups.tsv. For post-iHEGcn, start from its cohort.tsv row, source commit 097e76006e, the B and verifier_log paths in reconciliation.json, and kprog/x86/packet_bounds_ir.cpp. Its existing B retains its recorded refusal.
Blockers to this census closeout: none.
