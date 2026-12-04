X86 census refresh 3: partial closeout.

Snapshot 2026-12-04T19:39:21.492067+00:00. Generation and verification source: 097e76006ed21e10c3b76f78ca92cbb52e37eb9d.
Previous census accepted 286/385; retained landed gains 6; new refresh gains 4; accepted 296/385.
Assigned 79 requests: 6 retained accepted without generation or loads, 73 selected requests in 45 exact-input groups. Completed generation associations 72/73; representative generations 44/45. First-load attempts 37.
Cohort observations: {"accepted": 10, "pending-generation": 1, "refused": 68}.

Accepted/total before -> after:
- bcc: 25/25 -> 25/25.
- cilium: 59/64 -> 59/64.
- katran: 1/1 -> 1/1.
- otel: 12/14 -> 12/14.
- tetragon: 66/116 -> 68/116.
- tracee: 123/165 -> 131/165.

Production changes: zero. Existing accepted B and their verdicts remain retained. Requests with incomplete generation retain their preceding observations; pending generation is recorded separately from a checker refusal. No timing run occurred.
verdicts.tsv covers all 385 requests; cohort.tsv covers the assigned 79; decided.tsv preserves completed observations; pending.tsv lists unfinished work. remaining-groups.tsv groups requests by application, status and first refusal. Retained historical refusals outside the cohort are unchanged.
Retained candidate-to-master source mappings: copyhelper round15 maps 5b5e1ac7e0 to d330300223; round16 maps 95dcd158c5 to 29f87edfb9. The indexed post-XPJ8Pg acceptance uses ancestor cf4b3148cb. Source evidence and logs are named per request.

Runtime at snapshot: generator dispatcher 122547, generator worker 122550, controller 124698. processes.json records exact commands and descendants.
Expected generation finish estimate: 2026-12-04T19:41:48.241309+00:00 (mean completed representative generation seconds); checker loads follow each completed batch. This estimate changes with request size.
The unchanged task worktree /var/tmp/kprog-worktrees/kprog-xcensus22 is retained for its active generation and load dependencies. Worktree creation observed at 2026-12-04T17:28:36.626797+00:00; requested drop by 2026-12-04T19:58:36.626797+00:00; three-hour TTL 2026-12-04T20:28:36.626797+00:00. Continue supervising the existing jobs and preserve completed records before that cleanup boundary.

Exact next step: inspect /workspaces/kprog-raw/xcensus22/controller.log, generation-dispatch.log, progress.json, *.pid and processes.json. Preserve the existing dispatcher and controller. Do not start another generator or guest for their claimed B. The controller materializes identical-input associations, compares each completed B with its latest retained B through bsame.py, then uses vindex claim/add for each first load. It writes controller-end.txt on completion. Run report.py to refresh this receipt after jobs finish; then wt.sh drop xcensus22 and commit the updated receipt with csub/commit.sh.
Start from requests.tsv, pending.tsv, input-groups.json.gz, verification-identity.json, materialize.py, prepare.py and load.py. If a driver exits, reconcile its existing load-attempts.jsonl, claims and fresh verdict directories before continuing. All B, contexts and raw logs remain under /workspaces/kprog-raw/xcensus22/.

Blocker to full completion at this snapshot: 1 requests await completed generation/comparison/first verdict. Active jobs remain running.

Closeout session snapshot 2026-12-04T19:39:21.546485+00:00. Completed cohort observations have B, source commit, existing checker log, and first refusal where applicable. First-load attempt keys are unique. Production changes: zero.
Exact deadline continuation: supervise the existing dispatcher 122547, generator 122550 and controller 124698. At 19:50Z, if still active, publish completed records, stop only their verified current process tree, and continue unfinished requests in worktree xcensus23 at pinned source 097e76006ed21e10c3b76f78ca92cbb52e37eb9d. Compare B with bsame.py, honor vindex claims and retained verdicts, and load each different B once. Drop xcensus22 before requested 19:58:36Z (TTL 20:28:36Z). Start from this receipt pending.tsv and /workspaces/kprog-raw/xcensus22/{report.py,progress.json,processes.json,requests.tsv,materialize.py,prepare.py,load.py}. The finish estimate in summary.json uses completed representatives; the remaining request is still compiling.
