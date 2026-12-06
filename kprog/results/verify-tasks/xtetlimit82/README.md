xtetlimit82: contained partial-store cache verdicts and loop-exit instruction mapping

Production candidate 5fc9d038a101ec447fc6ee654b20b9665c11dff2 remains unlanded: Discard optional full-word scalar cache on contained partial stores (8 insertions, 7 deletions including its evidence row).
Inherited candidates: 84820b5159, 97048f0ab9, acb5976198, 1a5b59df06, 35345fb575. This session makes no production change.

Consumed xtetlimit81 completion records: generation.exit=0, load-driver.exit=0. Both named B differ from their retained predecessors by bsame.py. post-13aOPX received one first ordinary load and remains refused at B35891 after 16777217 processed instructions. post-1O5BCt reused the equivalent indexed refusal. Both frames are 504 bytes and contain 68053 instruction slots. This session repeated no generation, comparison, claim or ordinary load. vlog.py summarized the completed first load.

Counts on retained landed source: Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14. The twelve other Tetragon requests and all other applications were neither generated nor loaded; their recorded verdicts remain with their B and source commit. No gain was landed.

Instruction evidence: retained BTF text maps B35891 (w1 = w3) to P0x2393, mov ecx,r10d. B35890 is the P0x238d loop backedge, and B35893 applies the P0x2396 mask 0x3ff. first-refusal-mapping.json records the four-line rendering offset corrected by matching retained BTF text; bytecode-refusal-window.json and native-refusal-window.json retain the exact surrounding instructions. The first processing-bound stop has moved from the preceding candidate's B38159/P0x22c2 store to the loop-exit register copy. That stop alone identifies no new lowering change.

One permitted diagnostic capture for B at 5fc9d038a1 is running under PID 729897, started 2026-12-06T08:10:22Z; expected finish about 08:15Z. It uses the retained B and records annotations only; the indexed ordinary verdict is unchanged. Outputs: /workspaces/kprog-raw/xtetlimit82/diagnostic/{exit,analyze.exit,histogram.json,summary.json,full-state.log.gz,verdicts/}. The driver compresses the full-state log after analysis. The guest has no 6 GB generation limit. No other jobs were started by this session.

The inherited xtetlimit80 worktree was saved and dropped at 2026-12-06T08:11:32Z because no running job uses it. Candidate patches: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit80-20261206T081132Z/. Its commits remain in the shared object store. No task worktree remains for this task. Generation intermediates were already removed by the predecessor pipeline; raw B, proof objects, logs and verdicts remain.

Exact next step: consume the diagnostic completion and per-instruction state classes at B35891/P0x2393 and the loop backedge, with no repeated ordinary load. Run vlog.py on the diagnostic verdict log and keep it separate from the indexed first-load result. Use the measured annotation classes to choose the next source-faithful interval-lowering change, restoring the saved candidate chain in a fresh wt.sh task worktree if needed; keep the frame at most 512 B. Only a changed B gets a comparison and an indexed first-load decision. Land only on a named gain, then cover the other twelve.
Blocker: diagnostic capture running; no independent task work remains.

Raw run data and evidence remain under /workspaces/kprog-raw/xtetlimit81/ and /workspaces/kprog-raw/xtetlimit82/. The launcher and guest verification identities are retained in completion/verify-identity.json.
