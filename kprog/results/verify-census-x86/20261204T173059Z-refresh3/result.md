X86 census refresh 3: partial closeout.

Snapshot 2026-12-04T17:54:07.791290+00:00. Generation and verification source: 097e76006ed21e10c3b76f78ca92cbb52e37eb9d.
Previous census accepted 286/385; retained landed gains 6; new refresh gains 0; accepted 292/385.
Assigned 79 requests: 6 retained accepted without generation or loads, 73 selected requests in 45 exact-input groups. Completed generation associations 0/73; representative generations 0/45. First-load attempts 0.
Cohort observations: {"accepted": 6, "pending-generation": 73}.

Accepted/total before -> after:
- bcc: 25/25 -> 25/25.
- cilium: 59/64 -> 59/64.
- katran: 1/1 -> 1/1.
- otel: 12/14 -> 12/14.
- tetragon: 66/116 -> 67/116.
- tracee: 123/165 -> 128/165.

Production changes: zero. Existing accepted B and their verdicts remain retained. Requests with incomplete generation retain their preceding observations; pending generation is recorded separately from a checker refusal. No timing run occurred.
verdicts.tsv covers all 385 requests; cohort.tsv covers the assigned 79; decided.tsv preserves completed observations; pending.tsv lists unfinished work. remaining-groups.tsv groups requests by application, status and first refusal. Retained historical refusals outside the cohort are unchanged.
Retained candidate-to-master source mappings: copyhelper round15 maps 5b5e1ac7e0 to d330300223; round16 maps 95dcd158c5 to 29f87edfb9. The indexed post-XPJ8Pg acceptance uses ancestor cf4b3148cb. Source evidence and logs are named per request.

Runtime at snapshot: generator dispatcher 122547, generator worker 122550, controller 124698. processes.json records exact commands and descendants.
Expected generation finish estimate: 2026-12-05T05:27:39.291290+00:00 (2774.1 seconds per representative from retained larger-Tetragon generation; provisional); checker loads follow each completed batch. This estimate changes with request size.
The unchanged task worktree /var/tmp/kprog-worktrees/kprog-xcensus22 is retained for its active generation and load dependencies. Worktree creation observed at 2026-12-04T17:28:36.626797+00:00; requested drop by 2026-12-04T19:58:36.626797+00:00; three-hour TTL 2026-12-04T20:28:36.626797+00:00. Continue supervising the existing jobs and preserve completed records before that cleanup boundary.

Exact next step: inspect /workspaces/kprog-raw/xcensus22/controller.log, generation-dispatch.log, progress.json, *.pid and processes.json. Preserve the existing dispatcher and controller. Do not start another generator or guest for their claimed B. The controller materializes identical-input associations, compares each completed B with its latest retained B through bsame.py, then uses vindex claim/add for each first load. It writes controller-end.txt on completion. Run report.py to refresh this receipt after jobs finish; then wt.sh drop xcensus22 and commit the updated receipt with csub/commit.sh.
Start from requests.tsv, pending.tsv, input-groups.json.gz, verification-identity.json, materialize.py, prepare.py and load.py. If a driver exits, reconcile its existing load-attempts.jsonl, claims and fresh verdict directories before continuing. All B, contexts and raw logs remain under /workspaces/kprog-raw/xcensus22/.

Blocker to full completion at this snapshot: 73 requests await completed generation/comparison/first verdict. Active jobs remain running.
