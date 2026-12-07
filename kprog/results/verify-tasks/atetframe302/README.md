atetframe302: first verdict collected and indexed for post-JJoagQ B at 4a96fb14c5.

Candidate 4a96fb14c5: End private spill lifetimes on branch entries bypassing final reads. Six saved candidate-chain commits remain unlanded. No new production change in this continuation. Generation succeeded; bsame.py found different bytecode and vindex reserved its first load under atetframe300. One stock-checker load was collected and indexed with verification commit f55068655d978551b0ed876817f976d2fa2e3992.

B at 4a96fb14c5 refused at B54697 / P0x1b3c (native byte load into X12) because the sequence reached 65,537 jumps. Processed count 2,942,453; 73,772 instructions; frame 416 bytes. Retained B at 93fe750aa9 remains refused at B15510 / P0x1898 after 16,777,217 processed instructions, frame 416 bytes.

Counts before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Totals remain with the census.

The first-load transfer server PID 1392337 was stopped after collection. Spark worker PID 2181646 returned and its result archive is retained at /workspaces/kprog-raw/atetframe300/atetframe300-001-result.tar.gz. The task worktree was saved/dropped; six patches are at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe300-20261207T095339Z.

The one permitted state diagnostic was submitted as spark-relay/req/atetframe302-1.sh, using server port 38502 and current pod address 10.42.1.20. Its PID is reported in relay res/atetframe302-1.out when started. Expected finish is several minutes after pickup. It targets the indexed candidate B exactly (SHA256 7e1aa258850fa10738e4253e81699145553f7671411a5cadced4b9b22feb97b3); it does not replace the indexed verdict. Diagnostic server PID 1393824; background collection/analysis PID 1396596; Spark diagnostic PID not returned yet. Raw output and logs live in /workspaces/kprog-raw/atetframe302.

Background finish-diagnostic.py PID 1396596 collects the uploaded archive, runs analyze.py once, writes analysis.rc and diagnostic-summary.json, summarizes the diagnostic tail with vlog.py, and stops diagnostic server 1393824 on success. Expected finish is several minutes after relay pickup. The indexed first verdict remains unchanged.

Exact next step: read /workspaces/kprog-raw/atetframe302/analysis.rc and diagnostic-summary.json when ready. Record the dominant native instruction and fp-264/fp-280/fp-344 forms at B8553..8563 / P0x190c; the measured-cause endpoint then has its instruction evidence. Commit that measurement. If a lowering change is still needed, restore the saved six-commit chain in a fresh wt.sh worktree and change the measured next live value or interval transport, preserving native semantics and the frame bound. Generate post-JJoagQ only, compare with retained 4a96fb14c5 B, claim and load a changed B once. No repeat ordinary load for 4a96fb14c5. If analysis.rc is nonzero, inspect analysis.log and preserve the diagnostic archive without repeating the diagnostic.

Landing blocker: the named request remains refused. Diagnostic collection is pending.
