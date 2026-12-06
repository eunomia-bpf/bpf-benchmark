Candidate 0641e38aac: Preserve physical register alias dependencies in spill analysis.
Restored predecessor 9da16c8dff as 6808fa7a3d in the task worktree. Production fix: 6 lines; regression tests: 30 lines; freeze evidence: 2 lines. The alias fix is separate from the restored chain.

Retained post-JJoagQ at 9da16c8dff: refused, B44819, 4,929 processed, stack 392 bytes. No reload of this retained B. P0x13fc saves continuation 1288 with tag 9; B31347 saves tag-extraction shift 56 to externalized scalar storage. B33847 reloads it as scalar(), B33848 extracts a packed tag, and the return dispatch reaches tag 4 at P0x14bc. The focused MIR case classifies that shift spill as independent before the fix and dependent after it. Paired W/R destinations now preserve the explicit value dependency; unrelated implicit clobbers stay unknown.

Design: kprog/docs/design.md calls for a faithful ISA interpreter specialized to P and the standard static checker. Program values, native stores/restoration and the checker are unchanged. All 41 focused arm64 tests pass.

New candidate verdict and production landing are pending. Named application accepted counts on landed source: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Other fourteen requests retain their verdicts and follow a landed gain. Application census totals are unchanged.

Background generation PID 588153; pipeline PID 589786. Expected output by about 2026-12-06T06:15Z: /workspaces/kprog-raw/atetframe115/pipeline-state.json and pipeline.done, then load-results.json and vlog.txt for an actual load. Generation uses the 6 GB limit; the Spark guest uses 16 GiB outside it. The pipeline compares the retained atetframe111 B, stops on same, stops on claims 0 retained or 3 busy, and loads claim 1 reserved once. Verification source commit c65d03ba6587a59916d4e33853e8757c12664b10.

Exact next step: collect the pipeline result. Land atetframe115 only on a named gain; otherwise retain its verdict and save/drop the task worktree. After a landed gain, continue the remaining fourteen frame-group requests. A detached finalizer records the result and lands or saves/drops the worktree. No external blocker.

Final pipeline state: {"detail": "one indexed stock-checker load", "state": "complete", "verdict": "refused"}.
Worktree drop exit 0: saved /workspaces/kprog-raw/worktrees-saved/kprog-atetframe115-20261206T061128Z
removed /var/tmp/kprog-worktrees/kprog-atetframe115
New B verdict: /workspaces/kprog-raw/atetframe115/results/atetframe115-001/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ.log.gz	refused	B1247	R2 invalid mem access 'scalar'	processed=6134	stack=440
Named landed-source count: Tetragon 0/1 -> 0/1; other five applications 0/0 -> 0/0. Next: inspect the new verdict instruction and preserve the saved candidate chain.
