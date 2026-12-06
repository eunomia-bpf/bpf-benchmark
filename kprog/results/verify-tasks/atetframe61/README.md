# Tetragon branch-dependent frame cells

Source candidate: 8630d60224 (unlanded, worktree `/var/tmp/kprog-worktrees/kprog-atetframe60`). Production commits: 901d3db252 and 8630d60224; focused checks: 8b924458dc, with the document-ending check added by 8630d60224. Earlier candidate commits remain on this worktree's history.

The predecessor completed with finish.rc 0. B at 9ceb56e0ce was refused for both named requests. post-JJoagQ: first instruction B224287, processed 254290; post-BZEDvA: first instruction B228314, processed 82514. Both verdicts remain indexed, using verification source c65d03ba6587a59916d4e33853e8757c12664b10. The prior transfer server, PID 149347, was stopped after its command line identified atetframe60/server.py. No repeated load was made.

Tetragon representatives: 0/2 -> 0/2, two new candidate verdicts pending. Named frame group: 0/16 -> 0/16, with the other fourteen untouched. No other application was generated or loaded in this session. These are cohort counts; application totals remain the census's responsibility.

| Request | Prior frame | Single-cell reconstruction | Batch reconstruction prototype |
| --- | ---: | ---: | ---: |
| post-JJoagQ | 560 B | 560 B | 504 B |
| post-BZEDvA | 568 B | 568 B | 512 B |

The measured cells, storage 1306 and 1236 respectively, each have 232 definitions of 0 or 1 and two reads. Only ten blocks need the incoming value; three blocks specialize to the two paths. Removing that one cell leaves the frame unchanged. The broader transformation reconstructs all eligible private two-valued cells through their original defining branch paths. It preserves every register operation and predicate, removes the constant stores, and emits a constant at each read. A cell with an unknown definition, an address reference or an uninitialized path keeps ordinary storage. If control-flow expansion exceeds twice the original blocks, the original document is retained.

The prototype reconstructs 759 cells for post-JJoagQ and 757 for post-BZEDvA, with 22883 and 20622 cloned blocks. Its compiled frames are 504 B and 512 B. These are intermediate compiler measurements; newly generated B and its checker verdict are pending. The production pass additionally retains the document ending outside cloned blocks. Thirty branch, fallthrough and loop executions preserve results in focused checks, alongside initialization, address-reference and unknown-definition cases. The committed check also verifies document-ending placement.

Generation runs from the task worktree with two workers and a 6 GB limit per worker. The comparison/load driver compares each result with the retained atetframe60 B using bsame.py, then claims its key. Exit 0 retains the verdict and exit 3 defers; only exit 1 permits a first load. Its Spark1 guest loads run outside the generation limit. Same, retained and busy decisions are preserved in reuse-results.json and merged into load-results.json; finish.rc distinguishes final collection from interim decisions. Source-content changes are handled by gen.py's existing attempt archive and identity checks. All logs and archived attempts remain under /workspaces/kprog-raw/atetframe61/.

Next: read generate.rc, finish.rc and load-results.json; inspect only verdict, processed count and first-refusal instruction. Check each gen.json's source_commit and source_commit_end. On a named acceptance gain, land the inherited worktree with wt.sh land atetframe60, then generate only the other fourteen requests still without retained acceptances. With no gain, record the new instruction evidence and save/drop with wt.sh drop atetframe60. Stop transfer server PID 168935 only after checking its command line. Keep the worktree within its original TTL: remove by 02:55Z on 2026-12-06.

Background: generation parent 168476; comparison/load driver 168936; HTTP server 168935 on port 19561. The intermediate batch measurement parent 169125 has completed (rc 0). Expected final outputs: generate.rc and gen/*/gen.json, then atetframe61-001-result.tar.gz, load-results.json and finish.rc. Estimated completion about 00:45Z, including the source-identity follow-up generation if required. No acceptance gain is recorded yet.
