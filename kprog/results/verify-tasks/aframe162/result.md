Arm64 landed-source sweep: verdict snapshot

Snapshot 2026-12-06T08:29:55.086074+00:00. Generation source ea65d4d6d7d2b587cfc515ad8551a492fa4c6019 is on master and includes 0f7d290a8f. Verification source c65d03ba6587a59916d4e33853e8757c12664b10. Production changes: none. This continuation reads the existing aframe161 sweep; it performs zero generation, zero claims and zero loads.

The 66-request cohort contains 48 Tetragon and 18 Tracee requests without retained acceptances at launch. At this snapshot, 33 requests have generated records: 21 changed B received their first load (one accepted, twenty refused); twelve use retained indexed verdicts. All 18 Tracee requests have records; 15 Tetragon requests have records and 33 Tetragon requests remain in generation. Tracee post-zL9Ezm is accepted at ea65d4d6d7d2b587cfc515ad8551a492fa4c6019, processing 323,067 instructions. Each earlier verdict stays with its B and generating commit.

Accepted / total before -> after, using the original 349-request manifest:

| Application | Before | After | Indexed denominator |
| --- | ---: | ---: | ---: |
| bcc | 23/23 | 23/23 | 23 |
| cilium | 27/28 | 27/28 | 27 |
| katran | 1/1 | 1/1 | 1 |
| otel | 6/13 | 6/13 | 6 |
| tetragon | 66/115 | 66/115 | 114 |
| tracee | 136/169 | 137/169 | 154 |
| All | 259/349 | 260/349 | 325 |

The denominators describe two explicit request sets. /workspaces/kprog-raw/acensus2/requests.tsv supplies 349 manifest requests. The 325-request set is exactly the arm64 request set in the verdict index and in kprog/results/verify-census-arm64/20261204T091305Z-refresh/verdicts.tsv. Its accepted counts are 259/325 before and 260/325 after this snapshot. The manifest adds 24 requests without indexed verdicts: fifteen Tracee, seven OTel, one Cilium and one Tetragon. All 24 have recorded source objects and metadata. They were outside aframe161's newest-indexed-refusal selection and received no generation or load in this sweep. request-sets.tsv enumerates both sets and pending-requests.json names the 33 unfinished cohort members. The aframe161 before set already contains post-TNNfTY's retained acceptance; an additional increment for that request would count it twice.

vlog.tsv contains the summaries of all 21 actual loads. first-refusals.tsv records each completed request, verdict reuse, first refusal instruction, processed count and P label. instruction-evidence.json binds these facts to each B, source commit, verification commit, log, BTF source line and DWARF native label, with that P instruction decoded from the retained native proof object. The P label identifies the generated operation or fused native region enclosing the BTF source line. No source reconstruction or B regeneration was needed. All 32 refused request records have a P mapping; twenty correspond to actual loads and twelve to retained indexed verdicts. Accepted B requires no follow-up.

Routing for the continuing compiler tasks is recorded per request in first-refusals.tsv: Tetragon to atetframe, Tracee post-xKDiTz to agenerr, and the other Tracee refusals to arange for classification against their measured P region. This snapshot uses the landed sweep source; concurrent candidate measurements keep their own commits and verdicts.

Background state at 2026-12-06T08:30Z: generation PID 653115, collection PID 655966, HTTP server PID 655965 and lifecycle guard PID 656334 remain running. generate.rc and driver.done do not yet exist; no pipeline-error.txt is present. Raw output is /workspaces/kprog-raw/aframe161/{generate.log,driver.log,records.json,jobs.json,results/}. Generation is expected to end by 2026-12-06T09:00:12Z under its existing timeout; the worktree cleanup guard deadline is 09:10:12Z. The predecessor driver owns dispatch, collection, verdict indexing, worktree removal and its final receipt. This continuation leaves those processes unchanged and ends with this durable snapshot, following the no-wait rule.

Exact next step: after PID 655966 exits, read generate.rc, driver.log, records.json, jobs.json and driver.done; summarize newly collected first-load logs with vlog.py, update counts against this fixed before set, and append each remaining refusal's B/P mapping. Do not regenerate a completed request, repeat a claim or repeat a load. Keep the existing driver as sole collector while it runs. If it exits without driver.done, use its logs and existing claims to resume only uncompleted collection. The 24 manifest-only requests form a separate generation/status-reconciliation task; they are not checker refusals in this receipt.

Blocker to sweep closeout: 33 Tetragon generations remain unfinished. No production worktree was created by this continuation. Raw evidence and predecessor processes remain under their existing ownership.
