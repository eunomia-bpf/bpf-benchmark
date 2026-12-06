# post-BZEDvA stack metadata read lowering

Candidate production commit (not landed):
- d75956a405a4152942064f39a31af7737f9a3134 Preserve native stack indexes for arm64 metadata reads.

Collected atetframe159-001 exactly once and indexed its existing first-load verdict: B at 8d967d155b55839fbe226cba08e6d3f8aca956ee refused at the processing limit, B159438, P0x1590 (ldp x22, x21, [sp, #48]). Processed 16,777,217 instructions; deepest direct access 512 B; checker stack depth 504 B; total states 1,227,593; peak states 1,252,183. No repeat load was issued. The claim previously reserved by atetframe159 now has its retained refusal.

The new change keeps the native pre-opacity stack index for tag and pointer metadata reads, matching the existing stack-write representation. Host checks passed 16,208 runtime cases across all 16 tags, four widths and all in-range offsets. LLVM IR checks passed for all three constant metadata arguments. Production delta: 5 added/3 removed header lines, plus 89 test lines and 2 freeze-evidence rows.

Named-cohort counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census. No other requests were generated or loaded. Verification source for the candidate pipeline: c65d03ba6587a59916d4e33853e8757c12664b10.

Generation pipeline PID 116945 (gen.py PID 116947) started 2026-12-06T11:18:22.324725+00:00; expected generation completion 2026-12-06 11:25-11:35Z. Generation alone has the 6 GiB limit. Outputs: /workspaces/kprog-raw/atetframe163/generate.rc, prepare.rc, gen/, candidate-frame-measurements.json and candidate-comparisons.json. Once generated, the detached pipeline checks the 512 B direct-access bound, compares with the retained atetframe159 B using bsame.py, and runs vindex claim. Only a different B with exit 1 reserved is dispatched once via spark-relay/req/atetframe163-1.sh, in a 16 GiB guest. Exit 0 retained and exit 3 busy stop without a load. Expected returned archive: /workspaces/kprog-raw/atetframe163/atetframe163-001-result.tar.gz. Server, when started, records its PID in server.pid on port 20163. The relay returns the Spark worker PID in spark-relay/res/atetframe163-1.out. Its guest normally finishes 2-6 minutes after relay pickup.

The task worktree /var/tmp/kprog-worktrees/kprog-atetframe163 is retained only for the running generation. Continue before its 3-hour TTL; land it on a named-request gain or save and drop it otherwise. The candidate commit is also in the shared object store.

Exact next step: read generate.rc and prepare.rc. On successful preparation, read candidate-comparisons.json and the relay result, then collect the returned archive once with python3 /workspaces/kprog-raw/atetframe163/collect.py and summarize via coordinator/tools/vlog.py. A retained or busy claim gets no load. On acceptance add the acceptance freeze evidence and wt.sh land atetframe163. On refusal map its first instruction to P and save/drop this worktree unless the next bounded measured change is ready. If generation or the frame check failed, record its diagnostic before any claim or guest load. Do not re-dispatch the pending relay request while it exists.

Blocker: generation is the only running dependency. This session ends under COMMON.md's no-wait rule; no new candidate verdict or production landing is reported.
