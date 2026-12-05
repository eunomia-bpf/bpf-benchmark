# Private pointer-cell lifetime coverage

All 80 entry-live witnesses now have a recorded cause. The original predicate treats LLVM lifetime-start and lifetime-end annotations as escaping call uses. Tracee has 30/30 such witnesses; Tetragon has 50/50. Every witness has only direct 8-byte loads/stores, no stored cell address, no alias user, and the two lifetime annotations. The cells already exist in frontend bitcode, before normalization. The restored candidate therefore normalized none of them. Per-cell evidence names each original MIR slot and matching frontend alloca.

Candidate 009b179f8ff6f905ee3d702bbec685a23356ceff restores ec53ea14c2 and permits lifetime annotations while retaining the same-width, nonescaping, non-atomic predicate. It qualifies all 80 witnesses. Source compilation succeeded. The focused private-lifetime fixture promotes to its input pointer; escaping, mixed-width and atomic cells retain their accesses. Production diff against the task base: 192 additions and 48 deletions; freeze-open rows: 3 additions. The candidate is committed in its task worktree and has not landed.

| Application/request | Accepted before -> after | Retained main frame | Retained rounded chain | Corrected eligible witnesses |
| --- | --- | --- | --- | --- |
| Tracee/post-MtIuQx | 0/1 -> 0/1 | 640 B | 640 B | 30/30 |
| Tetragon/post-6yvtCV | 0/1 -> 0/1 | 728 B | 736 B | 50/50 |

These are named-pilot counts. Cohort sizes remain Tracee 19 and Tetragon 33; application/cohort counts were not refreshed. New checker loads, new verdicts and new claims: 0. Retained frames remain attached to their earlier B; candidate frame measurements and verdicts are pending.

The initial generation was stopped after both first-variant frontend/normalized bitcode files were captured and the lifetime-only cause was established. Its own process group was stopped; no other process was changed. The corrected compilation resumes from those retained frontend files, which still contain the original volatile accesses, using the worktree's corrected compiler and ordinary backend pipeline. It does not repeat native generation or preprocessing. Both requests lack retained acceptances.

Background job PID 770788, started 2026-12-05T11:09:36Z; launcher /workspaces/kprog-raw/xframe54/candidate.sh; output log /workspaces/kprog-raw/xframe54/candidate-generation.log; completion markers candidate-generation.exit and candidate.finished. Expected completion by approximately 2026-12-05T11:35:00Z, based on the previous pilot generation durations; actual completion is pending. Objects/identity/logs: /workspaces/kprog-raw/xframe54/candidate-gen/<run>-<request>/. Frontend, normalized bitcode and MIR: /var/tmp/kprog-tmp/xframe54/. Audit records and per-cell evidence: /workspaces/kprog-raw/xframe54/.

Exact next step: after candidate-generation.exit exists, inspect the two gen.json statuses and run python3 /workspaces/kprog-raw/xframe54/measure.py. It compares each B with xframe52 using bsame.py, measures every internal call chain with frames rounded to 32 bytes, and stamps verification source c65d03ba6587a59916d4e33853e8757c12664b10 into the generation records. The running compilation's initially loaded metadata used an earlier verification-source stamp; run measure.py before using those records. verification-source.json records the current source. No checker has run under either stamp.

For a different B whose complete chain fits 512 B, build the recorded request context and use vindex.py claim before its single run_guest.sh load in a fresh output directory; add the resulting verdict. Same B keeps its retained verdict. Do not apply the generation memory limit to a guest. Land with wt.sh land xframe54 only after a named pilot acceptance, then generate the still-refused cohort. If neither candidate fits, record candidate frames and continue from its retained normalized bitcode/MIR. Preserve this active worktree /var/tmp/kprog-worktrees/kprog-xframe54 while its job runs; it has the normal three-hour TTL.

The cause-and-correction step is complete with per-cell evidence. Frame reduction, executable comparison, guest acceptance and landing await the running compilation. No performance work occurred.
