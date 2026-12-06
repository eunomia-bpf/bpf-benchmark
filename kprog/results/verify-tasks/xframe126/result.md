# xframe126 result

Production candidate: 5364e16c9c — Lower native stack releases with saturated byte-prefix masks (35 insertions, 15 deletions in three files). Recovery commits: 70044015fd, 97be8168c3, 5710d3191a, c12ab98066. These commits remain unlanded in /var/tmp/kprog-worktrees/kprog-xframe126.

Retained post-0s9h2j B at 968c643399 was refused at B455718 after 16,777,217 processed instructions; frame chain 480 bytes, 458,419 slots. One state-log diagnostic captured 673,445 visits, including 572,210 in the release helper and 454,460 helper visits attributable to P0x1553, P0x1563, P0x1577, P0x157b and P0x157c. The retained rotating log covers captured records only. No repeated ordinary load was performed in this session before the new pipeline.

The shared helper now lowers arbitrary byte intervals with saturated word-prefix masks. Standalone conditional jumps 595 -> 4; slots 3055 -> 1531. All 121 focused tests pass, including undefined-behavior-instrumented interval cases. Python and shell driver syntax pass.

Counts before -> after: Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116; Tracee named 0/19 -> 0/19, application 132/165 -> 132/165.

Active pipeline PID 81012; children at 2026-12-06T16:35:29.637851+00:00: 81016 python3. Started 2026-12-06T16:33:36Z; generation expected about 16:41Z, load about 16:42Z. Outputs: /workspaces/kprog-raw/xframe126/next/. Generation alone uses 6 GB on CPUs 12-19; guest loads use 24G on CPUs 12-15 outside that limit. Worktree created about 16:25Z; land or save/drop before 19:10Z. The predecessor xframe125 worktree has been saved and dropped.

Exact next step: read next/generation.exit, next/pipeline.finished and next/load.json; summarize the new checker log with coordinator/tools/vlog.py. Repeat no completed comparison, claim, load or diagnostic. If the candidate is accepted, land with wt.sh land xframe126, then generate only the other named requests still lacking a retained acceptance from the recovered 52-request list. If refused, map its stop and retain that verdict next to 968c643399; save/drop the task worktree and base the next lowering on the measured shared-helper call sites. If generation or layout failed, finish only its missing step. Verification source commit is recorded by next/load.py. No external blocker was found; generation and its one changed-B verdict are the remaining dependency.
