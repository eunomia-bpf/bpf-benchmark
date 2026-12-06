# Packed Boolean publication candidate

Candidate bfd35e81f5 packs the four Boolean result lanes written at native P0x1d30 and restores all sixteen native stack bytes at the matched final reduction P0x2137. Its parent f068143d58 restores saved candidate 601cb56ea4 on current master. Neither candidate commit has landed.

The native producer is MOVZX EAX,BPL at P0x1d2c. The existing closed-lifetime proof covers 297 native instructions, the indexed publication, and four final readers at P0x2137/P0x213b/P0x213f/P0x2143. The added guard rejects frame-address escape through another store. Within that lifetime there are no other array readers or stack arguments to helpers. All sixteen bytes are restored before the final reduction. A later four-byte store at P0x2436 and map-key address at P0x2441/P0x2446 demonstrate why later frame contents remain preserved. Native comparisons, modulo-2^32 arithmetic and stack lifetimes retain their semantics.

Focused validation passes 155 mode/prefix/Boolean-value cases, comparing both the final reduction and every restored lane. The indexed fold is enabled at P0x1d30; the separate unrolled fold retains its existing stores. The rendered C used for inspection was removed after these checks.

| Application | Before retained landed acceptance | Current retained landed acceptance |
| --- | ---: | ---: |
| Tetragon | 0/14 | 0/14 |

Tracee, BCC, Katran, Cilium and OTel were untouched. The remaining twelve Tetragon requests have not been generated or loaded in this task.

Generation and the first-load driver run as PID 114235 from /workspaces/kprog-raw/xtetlimit110/run.sh. Expected completion is approximately 2026-12-06T15:17Z. The script limits generation alone to 6 GB, runs loads outside that limit, checks frame sizes, compares each B against xtetlimit108 with bsame.py, and stops on same/retained/busy before any load. Only a reserved changed B receives its first load and vindex add. Each actual log is summarized with vlog.py. No verdict or frame size for this candidate is claimed yet.

Exact next step: read generation.exit, load-driver.exit, frames.json and load-results-all.json after the pipeline finishes. If generation or frame validation fails, retain that evidence and fix the measured lowering. If the representatives gain, land the candidate through wt.sh land xtetlimit110 and cover the other twelve still-refused requests. Otherwise record each verdict and its source commit, retain the candidate with wt.sh drop xtetlimit110, and use the newly measured first refusal to name the next compiler step. Do not reload a retained B. Keep the task worktree while its pipeline uses it, then land or save/drop it before its three-hour TTL. Scratch is /var/tmp/kprog-tmp/xtetlimit110 and must be removed when its generation step ends; raw data remains under /workspaces/kprog-raw/xtetlimit110.

Blockers: no external blocker. The active validation pipeline is the remaining step.
