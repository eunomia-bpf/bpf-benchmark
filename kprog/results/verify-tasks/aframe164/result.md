Arm64 landed-source sweep closeout: aframe164

Snapshot 2026-12-06T09:03:46.537273+00:00. Generation source ea65d4d6d7d2b587cfc515ad8551a492fa4c6019, landed on master and including 0f7d290a8f; verification source c65d03ba6587a59916d4e33853e8757c12664b10. Production changes: none. This continuation read the completed aframe161 outputs and performed zero generation, zero claims and zero loads. The task step was receipt closeout; no production worktree was required.

The fixed cohort contains 66 requests: 48 Tetragon and 18 Tracee. aframe162 recorded the first 33 completed requests. Its remaining 33 Tetragon requests now comprise nine refusals (one changed-B first load and eight retained indexed verdicts) and 24 incomplete generations. All 21 dispatched batches were collected and driver.done records complete. generate.rc is 124: the existing generation command reached its two-hour timeout. None of the 24 incomplete requests has gen.json or a completed B object in its generation directory. Their previous B/verdicts remain recorded; these entries received no new checker verdict. generation-incomplete.tsv and generation-incomplete.json name exactly these requests.

The completed sweep contains 42 requests with verdicts: 41 refused and one accepted. It has 22 actual first loads (21 refused, one accepted) and twenty retained indexed refusals. Tetragon has 24 completed refusals and 24 incomplete generations. Tracee has seventeen refusals and the aframe162-recorded acceptance post-zL9Ezm. Every earlier verdict remains with its B and generating commit. Each new first load used claim exit 1, and all eight newly collected retained results used claim exit 0. No claim or load is repeated here.

Accepted / total against the fixed aframe161 before set:

| Application | Before | After | Indexed denominator |
| --- | ---: | ---: | ---: |
| BCC | 23/23 | 23/23 | 23 |
| Cilium | 27/28 | 27/28 | 27 |
| Katran | 1/1 | 1/1 | 1 |
| OTel | 6/13 | 6/13 | 6 |
| Tetragon | 66/115 | 66/115 | 114 |
| Tracee | 136/169 | 137/169 | 154 |
| All | 259/349 | 260/349 | 325 |

The indexed 325-request set moves from 259/325 to 260/325 over the sweep. This continuation changes neither accepted count from aframe162. request-sets.tsv preserves aframe162's fixed membership rather than reading a moving index. The 24 manifest-only requests (15 Tracee, seven OTel, one Cilium, one Tetragon) are separate from the 24 generation-incomplete Tetragon cohort requests. Both groups remain in the 349-request manifest denominator.

vlog.tsv summarizes all 22 actual-load logs with coordinator/tools/vlog.py; new-vlog.tsv isolates the one additional load. New first-load request post-Z9ztjU was refused at B3227 after 1,335 processed instructions, mapping to P 0x7c8. new-first-refusals.tsv records all nine additional refusal mappings, retained-log ownership and routing. instruction-evidence.json contains all 41 refusals plus the acceptance, with B identity, generation and verification commits, BTF source line, DWARF native label, retained native proof object and decoded P instruction. A P label identifies the generated operation or native region enclosing the source line; line distances are retained. The new B/P evidence forms the shared handoff for atetframe and arange; these nine interval-typing refusals route to arange. Existing handoffs from aframe162 stay recorded.

Verification of this receipt: all 33 delta keys exactly match aframe162's pending list; its 33 completed records are unchanged; all dispatched batches are collected; all 41 refusals have P mappings; all nine new verdict records have existing B/log paths; first-load and retained claim modes agree with their index records. Receipt processing initially ended with exit status 139, then completed with Python fault reporting enabled; summary-diagnostic.log and summary-final.log remain in the raw directory. This processing performed no generation, claim or guest load.

Lifecycle: the predecessor generation and collection processes have exited. Its worktree was removed after generation and packaging. This continuation starts no background jobs. Raw evidence remains under /workspaces/kprog-raw/aframe161/ and receipt processing under /workspaces/kprog-raw/aframe164/.

Exact next step: arange consumes new-first-refusals.tsv and the B/P evidence, with atetframe sharing the Tetragon handoff. A separate continuation resumes only the 24 requests in generation-incomplete.json at the pinned landed source, retaining their existing partial generation logs; on completion compare B with its retained B using bsame.py, stop on same or a retained claim, and perform only a reserved first load for a changed B. The 24 manifest-only requests remain a separate generation/status-reconciliation task. No completed request needs regeneration or another load.

Blocker to full cohort verdict coverage: the existing two-hour generation timeout left 24 Tetragon requests without completed B. All completed requests have verdicts and instruction evidence. No production landing is needed for this read-only task.
