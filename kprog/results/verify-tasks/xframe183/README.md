xframe183, 2026-12-07T10:01:58.558479+00:00

Unlanded production commits in task worktree:
3bce217126 Preserve zero-extended ALU32 values in private spill webs (restores d85a0b9e57).
901d8c235a Release completed scalar layout analysis tables before demand propagation (restores 4fac9fcf36).
c03109b5e3 Remove unread private spill components before frame placement.

The new change removes direct private reaching-definition components that have
no loads, before widening and interference placement. Address-exposed cells,
volatile and atomic stores, and any definitions reaching partial or full reads
remain. Nine branch, overwrite, partial-write, loop and observable-store cases
passed; tests live in kprog/verify/test_frame_webs_dead_stores.py. All candidate
commits follow design.md: 受保护的 service 把忠实解释器 I 特化到 P.
No production commit has landed and no acceptance is claimed.

Retained-object measurements for post-0s9h2j:
B at 40253dc308: physical frame 440 B; 59 direct access offsets; 436 directly
accessed bytes; one entry zero store at -416. B at 4fac9fcf36: physical frame
840 B; 105 offsets; 836 directly accessed bytes; 20 entry zero stores covering
-832..-680 in 8 B steps. Width signatures: 103 offsets use only 8 B accesses,
one uses 1 B and 8 B, and one uses 4 B. The added physical extent is 400 B.
Earlier refusal remains B1 / 2 processed at 4fac9fcf36; earlier B336894 /
P0x3e7 / 416 processed remains at 40253dc308. Neither B was regenerated or
loaded in this session. Raw per-offset access evidence is under
/workspaces/kprog-raw/xframe183/xframe178-frame-accesses.json and
xframe181-frame-accesses.json.

The retained B differ in five compiler files, not solely the three-line
widening change. Original MIR was removed by xframe182. Original object IDs
and the bytes caused by d85a0b9e57 alone cannot be recovered from the objects.
The running generation records frame declarations before PEI intermediates
are removed, along with placement/lowering reports, under raw/live/.

Running pipeline PID 1400187; generation PID 1400189. One generation on CPUs
8-19 under 6 GiB; guest loads run outside that limit. Expected completion
about 2026-12-07T11:42Z (previous duration 5,832 s). Worktree
/var/tmp/kprog-worktrees/kprog-xframe183; TTL 2026-12-07T12:55:38.492019+00:00.
Generation source is c03109b5e3. Outputs:
/workspaces/kprog-raw/xframe183/generation.exit, gen/, load.exit, load.json,
candidate-layout.json, bsame.log and live/. The driver compares with retained
xframe181 B; same retains its verdict. A rounded frame above 512 B is recorded
unloaded before a claim. Otherwise claim 1 permits one load; 0 retained and
3 busy skip. Load verdicts name the verification source and enter the index.

Counts before -> after (supplied snapshot, no census or new verdict):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Exact next step: once generation.exit/load.exit exist, inspect load.json and
candidate-layout.json plus frame headers and placement reports in live/.
If frame is still above 512 B, map the surviving frame objects and widened
webs to their reported lifetimes and reduce their measured contribution.
If there is a named acceptance, land xframe183 with wt.sh land and retain the
verdict at the landed source; otherwise save/drop after reading diagnostics.
No completed generation, comparison, claim or load is to be repeated.
Blocker to landing: candidate generation and its first verdict are pending.
