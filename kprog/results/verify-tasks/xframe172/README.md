# Native return-dispatch spill lifetime

xframe172 read the completed 632b88c3a4 diagnostic and implemented a
byte-liveness-based private spill retirement candidate on current master.
No production change has landed; generation and its one-load driver are running.

Whole-run diagnostic for post-0s9h2j: 16,777,217 processed instructions,
24,176 distinct B indices; retained refusal at B49051, frame 448 B.
Three largest disjoint backward-edge regions:
- B349..B334116: 16,276,780 visits (97.0172%).
- B336956..B336970: 195,252 visits (1.1638%).
- B336982..B336986: 59,595 visits (0.3552%).
Leading head B49057: 209,244 whole-run visits. Its 24,952 explicit suffix
records show fp-328 with 2,774 forms, fp-424 with 2,773, R0 with 2,081.
Value-form counts describe the retained rotating suffix; visit counts describe
the whole diagnostic. Raw capture: /workspaces/kprog-raw/xframe170/diagnostic/.
No diagnostic or retained bytecode load was repeated in this session.

fp-328 is written at B48666 and B48852 after native MOV RDX,RSI;
B48806/B48990 reload it for native copy-loop comparisons. From B49057,
the first reachable read without overwrite is B50075, in one native SP
continuation; the other continuation overwrites it before any read.
The candidate clears a private eight-byte spill at a native SP-dispatch
successor entry only when byte liveness proves its old contents unread on
every following path. A successor that reads even one byte keeps the slot;
addressed or unrecognized storage keeps its existing lowering. Shared
successors use their entry liveness across all parents. Native reads, writes,
branches, helper contracts and the standard checker retain their semantics.

Candidate commits (task worktree; unlanded):
f614b26d0ffb2d4a45cc8ca120b84792a7b6a5b9 Canonicalize dead private spills at native return-dispatch successors.
13fdc93443f275b7c95b89b97cef972dd14ac9ee Keep saved-tag definitions with the recovered native stack lowering.
The six retained source files recover 632b88c3a4; the new lowering is 22
additional lines in kprog/verifier_shaping.py plus two freeze evidence rows.
Focused checks pass: live successor, dead successor, partial-byte read,
addressed storage, shared successor; ten interpreted original/transformed
CFG outcomes match. The first generation ended before B because a restored
header dependency was omitted; attempt1/ retains that result. The second
commit restores that dependency before the current generation.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1130636, started about 2026-12-07T04:39Z; expected completion
about 04:50Z. Generation uses CPUs 16-19 and a 6 GB virtual-memory limit.
Guest loads run outside that limit. Raw output /workspaces/kprog-raw/xframe172/.
Worktree /var/tmp/kprog-worktrees/kprog-xframe172 remains for the running job;
its three-hour TTL ends approximately 07:30Z. No other job was changed.
The driver compares with the retained xframe168 object using bsame.py,
claims only changed B, loads only on reserved, adds the verdict and runs
vlog.py. The inherited verification-reader source is
42fcceacadeccb063f960d8a1beeaca6b036c403; load.json records its actual identity.

Exact next step: read generation.exit and load.exit/load.json. On a completed
load, record verdict, processed count, first refusal index and frame from
verdict-summary.log; inspect the lowering observations for successor-entry
retirement. Land with wt.sh land xframe172 on a named gain. Otherwise retain
the cause and save/drop with wt.sh drop xframe172. If generation fails, use
its retained compiler error to finish only that step. Commit the completed
receipt with csub/commit.sh. Remove this task's scratch after instruction
mapping. The session ends while the job runs, as required by the no-wait rule.
Blocker: candidate generation/verdict pending; no checker verdict exists yet
for the changed B.
