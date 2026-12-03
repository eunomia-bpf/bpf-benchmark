# x86 per-program census refresh

Snapshot: 2026-12-03T08:59:52.356972+00:00. Generation source: `10bc606d7d8e499568df55f2004dc3906a2ffda0`. Verification utility: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Raw output: `/workspaces/kprog-raw/xcensus10/`. This snapshot contains completed outcomes and pending requests at that source.

| Application | 12-02 accepted/loaded | 0600Z accepted/loaded | Stopped-source accepted/loaded | Current accepted/loaded | Pending | Generation errors |
|---|---:|---:|---:|---:|---:|---:|
| bcc | 19/25 | 20/25 | 24/25 | 24/25 | 0 | 0 |
| cilium | 33/64 | 33/64 | 38/64 | 57/64 | 0 | 0 |
| katran | 0/1 | 1/1 | 0/1 | 1/1 | 0 | 0 |
| otel | 2/14 | 6/14 | 5/14 | 8/10 | 4 | 0 |
| tetragon | 17/117 | 19/116 | 7/14 | 0/0 | 117 | 0 |
| tracee | 17/167 | 17/167 | 0/0 | 0/0 | 167 | 0 |
| Total | 88/388 | 96/387 | 74/118 | 90/100 | 288 | 0 |

Both named predecessor process groups, 1621668 and 1561812, were terminated as requested. Their source-specific snapshot is preserved in xcensus8-counts.tsv and xcensus8-verdicts.tsv; xcensus8-attempts.tsv records all 120 load attempts, including post-8hwEv5 and post-CXLviq without loader JSON at interruption. Their outputs remain at /workspaces/kprog-raw/xcensus8/. The stopped worktree was saved and removed.

The refreshed run has six generation workers on CPUs 8-19, a 6 GiB virtual-memory ceiling per subprocess, and a 3 GiB guest with two loader workers on CPUs 8-9. Native-link and packet-bounds are task-local binary copies, identified by compiler.sha256. Byte-identical retained B objects inherit their existing verdict. A byte-identical B assigned to the active xhelparg2 run waits for its recorded outcome. Verification source hashes are checked before and after each new-load batch.

The original BCC losses post-12BpXc and post-hrK7nx were introduced by 5703027559f9294c387e51a8d321792429d81815 and repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. The xcensus6 receipt records both repaired requests accepted and 22/25 BCC accepted with no previous acceptance lost. The stopped source records 24/25 accepted. The refreshed source also records both repaired requests accepted, with 6,822 processed instructions each and stack depth 48; all 25 BCC requests have completed with 24 accepted.

The five newer Katran/OTel losses were introduced by 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1 and repaired by f1204c09b0413a27c1fa8d799b6cd8852dec0db9. The xregress2 receipt records five new acceptances. This census records its own source-specific B and verdicts.

post-JnVyYp previously ended during packed-MIR llc-18 object emission because the configured 4096-byte BPF stack limit was exceeded. Its fresh generation is recorded independently when complete.

verdicts.tsv includes every request, source commit, generated B hash, loader identity, first refusal, B index and processed instruction count. generation.jsonl preserves completed generation records. groups.md groups each first refusal by application; transitions.tsv compares completed outcomes with both requested baselines and the stopped source. New verifier logs are summarized with vlog.py before excerpts are read.

Transitions among completed outcomes:
- 20261202-baseline, refused to accepted: post-9830Es, post-ISfYZl, post-MYuEid, post-U4xewU, post-pE4Jx8, post-1nhecH, post-7bhy3x, post-8UQlcG, post-9SR0WJ, post-EN3R8x, post-H7ZACD, post-IwWAfa, post-JQno3I, post-Jv6IVi, post-MTQxi2, post-PyuQ7G, post-RfQgIX, post-TztHQI, post-UDZwHw, post-ZKqgCu, post-cMnunJ, post-dCOhmA, post-dJeNq5, post-ep3Uok, post-ifooDe, post-lDNzGx, post-mUHv5U, post-odVNUI, post-tH0EJj, post-nviD7W, post-4MUfKG, post-OFJ1eS, post-PEKabK, post-VDKo39, post-kGVjUk, post-rt7zhn.
- 20261202-baseline, accepted to refused: none.
- 20261203T0600Z, refused to accepted: post-12BpXc, post-9830Es, post-U4xewU, post-hrK7nx, post-1nhecH, post-7bhy3x, post-8UQlcG, post-9SR0WJ, post-EN3R8x, post-H7ZACD, post-IwWAfa, post-JQno3I, post-Jv6IVi, post-MTQxi2, post-PyuQ7G, post-RfQgIX, post-TztHQI, post-UDZwHw, post-ZKqgCu, post-cMnunJ, post-dCOhmA, post-dJeNq5, post-ep3Uok, post-ifooDe, post-lDNzGx, post-mUHv5U, post-odVNUI, post-tH0EJj, post-4MUfKG, post-OFJ1eS, post-PEKabK, post-kGVjUk, post-rt7zhn.
- 20261203T0600Z, accepted to refused: none.
- stopped-d57162001f, refused to accepted: post-1nhecH, post-7bhy3x, post-8UQlcG, post-9SR0WJ, post-EN3R8x, post-H7ZACD, post-IwWAfa, post-JQno3I, post-Jv6IVi, post-MTQxi2, post-PyuQ7G, post-RfQgIX, post-TztHQI, post-UDZwHw, post-ZKqgCu, post-cMnunJ, post-ep3Uok, post-lDNzGx, post-odVNUI, post-nviD7W, post-4MUfKG, post-OFJ1eS, post-VDKo39.
- stopped-d57162001f, accepted to refused: none.

Next: continue the existing generation and load processes from generation.pid and loads.pid; run status.py and inspect generation.rc and loads.complete. When all decisions are present, run prepare-receipt.py, inspect counts.tsv and transitions.tsv, commit the complete receipt, then drop the unchanged xcensus10 worktree. Isolate only new accepted-to-refused requests.
