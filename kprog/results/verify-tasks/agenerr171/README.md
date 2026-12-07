Tracee post-xKDiTz: native copy bound exit

Candidate commit 336c922b4a completes the native equality exit inside the final nonzero-byte iteration. The zero-byte exit takes precedence. Native memory order, next index, byte value and NZCV are retained. The design sentence is: I is a faithful translator that inserts no checks.

Restored candidate commits on current master: 9e5c64509c (806668c173), c5afd4e876 (14c25742bd), bcbd098b4b (e26e213a21), 4156887568 (79d181488c). The production change is 336c922b4a. These are candidate hashes; landing may change them.

The completed e26e213a21 diagnostic capture was analyzed once for iterator heads. At the iterator return, R6 and R9 vary in snapshots but are overwritten before their next read in direct bytecode liveness. Varying live direct stack fields follow; the evidence JSON retains every interval. Indirect stack aliases are not resolved by this liveness analysis.
B52654 / P0x4700: 96 visits, 96 snapshots; varying live fields fp-8, fp-264, fp-304, fp-320, fp-328, fp-336, fp-344, fp-192.
B50682 / P0x44c8: 96 visits, 96 snapshots; varying live fields fp-8, fp-264, fp-304, fp-320, fp-328, fp-336, fp-344, fp-192.
B54626 / P0x4938: 92 visits, 93 snapshots; varying live fields fp-8, fp-264, fp-304, fp-320, fp-328, fp-336, fp-344, fp-192.

Seven tests passed: generic native memory/register/NZCV comparisons (including zero and bound exits and overlapping copies), map-copy comparisons, and stack-coordinate checks.

Pipeline state: generation-running. Source and verification commit: 336c922b4a51276414231471f12fd42623cdf549. Generation is restricted to post-xKDiTz, CPUs 8-19, one process limited to 6 GiB. Guest loads use 16 GiB outside that limit. bsame decides by its printed word; indexed claims decide reuse, reservation or busy before a changed B is loaded once.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. No other application is generated or loaded.

Retained e26e213a21 B remains refused: processed 16777217, total_states 1444590, peak_states 44618, first final instruction B53595/P0x4850, checker stack 384+0, rounded static section-frame sum 416 bytes. That verdict stays with that B.

Background jobs: generator PID 1623404, collector PID 1625327, loadserver PID 1623593, postprocess PID 1625979.
Expected finish: generation and one Spark first-load result usually within ten minutes; the relay starts within about 30 seconds of dispatch. Outputs: generate.done, static-frame.json, records.json, jobs.json, dispatch.log, results/agenerr171-000/, completion-summary.json, collection.done and worktree-land.log or worktree-drop.log under /workspaces/kprog-raw/agenerr171/.

NEXT: the detached collector finishes generation, compares B, records a rounded frame chain above 512 bytes without loading, otherwise claims and dispatches a different B once via agenerr171-2.sh on spark1. It collects and indexes the result, lands on acceptance or saves and drops the worktree on refusal, then updates this receipt. The coordinator reads completion-summary.json, summarizes the checker log with vlog.py (verdict, processed count and final instruction only), and uses candidate.c.gz plus BTF mapping to name the next native instruction if refused. No second diagnostic capture is scheduled.

Blocker: the named request has no landed acceptance.
