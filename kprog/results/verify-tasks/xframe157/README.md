xframe157 result

Recorded xframe156's completed first verdict without repeating its claim or
ordinary load: post-0s9h2j, B at 58d780902183, refused at the processing
limit; 16,777,217 processed, first refusal B77870, frames 472+0 bytes,
rounded chain 480 bytes, 338,611 instruction slots, one .text helper.
Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.
Its indexed refusal remains attached to that B and generating commit.

One permitted full-run diagnostic for that B completed successfully.
The counters cover all 16,777,217 visits, with zero kernel-read failures
and zero out-of-range instruction indices. Its largest attributable P
regions, compared with xframe154's diagnostic of B at d630d8db68fb:
- POP restoration: 7,767,479, 46.298%, +928,044 visits, +5.532 points.
- Other P lowering: 4,252,914, 25.349%, +548,191 visits, +3.267 points.
- Frame retirement: 465,642, 2.775%, -89,086 visits, -0.531 points.
Map-lookup calls: 464,944, 2.771%, -2,316,136 visits, -13.805 points.
Unattributed: 3,826,238 visits, 22.806%, +5.537 points.
The leading POP group is source line 5811, 1,816,372 visits;
B54976-B54983 each have 102,751 visits. P-region-evidence.json preserves
all region counts and instruction records. Full instruction attribution,
visit counters and the compressed 49 MiB state log remain under
/workspaces/kprog-raw/xframe157/. Diagnostic results leave the indexed
verdict unchanged.

Recovered the candidate chain onto current master in the task worktree:
0eb7ae3885 Recover saved-cell lowering for measured POP analysis.
ebafb0ce6c Normalize saved POP tags with an exact constant lookup.
7f8d2539f6 Retire readonly helper saved-cell metadata once.
e1e3fa86cc Restore saved scalar POP tags directly.
62a26f3d4a Normalize saved POP tags with fixed arithmetic.
The new change is 5 additions / 7 deletions in the production header plus
one freeze evidence row. It handles valid saved tags with one interval
test: fixed arithmetic retains pointer tags 1..8 and maps saved scalar 9
to scalar 0, preserving the prior raw-byte fallback and stack updates.
Design sentence: specialization step 2 lowers the faithful simulator into
straight-line instruction handlers. No new refusal condition is added.
Five recovered targeted tests pass. Both changed POP transfer tests pass,
including 491,520 saved-cell combinations and final-cell differential
checks under undefined-behavior instrumentation. A separate BPF lowering
unit records two conditional branches before and one after, nine
instructions in both cases. An initial test invocation had an import-path
error; the corrected invocation and its passing output are retained.
The previous worktree is saved/dropped and its consumed intermediates are
removed; raw objects, logs and verdicts remain.

Counts before -> after (supplied snapshot; no landing or new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
No production change has landed and no new acceptance is claimed.

Pipeline PID 729079 started near 2026-12-07T00:21:17Z; generation PID
729082, generator child 729114, clang PID 729197 at receipt time.
Expected generation finish about 00:28Z and load finish about 00:29Z.
Outputs: /workspaces/kprog-raw/xframe157/{generation.exit,generation.log,
load.json,bsame.log,claim.log,verdict-summary.log,load.exit,pipeline.finished}.
Generation alone has the 6 GiB limit; the 16 GiB guest runs outside it on
CPUs 16-19. The driver compares against retained B at 58d780902183,
stops on bsame same or retained/busy claim, and loads a changed reserved
B once. The task worktree is /var/tmp/kprog-worktrees/kprog-xframe157.
Land or save/drop before 2026-12-07T02:47Z; TTL ends near 03:17Z.

Exact next step: when pipeline.finished exists, read generation.exit,
load.json and verdict-summary.log without repeating the claim or load.
On a named gain, land with wt.sh land xframe157, then generate only other
named requests still without retained acceptance from the recovered list.
On refusal, record the instruction/frame evidence and save/drop xframe157;
the new B permits one full-run diagnostic to select its measured cause.
On generation error, finish only that missing step. Remove consumed
compiler intermediates after the pipeline ends. No infrastructure blocker
is recorded. The job is running; this session ends without waiting.
