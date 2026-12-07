xframe180 continuation of xframe179, 2026-12-07T06:54:39.029982+00:00.

Retained B at 40253dc30837ee200dee43b745f01025e3b784ac was refused at
B336894, P 0x3e7, after 416 processed instructions. vlog.py reports stack
432+0 B. instruction-evidence.json records a 440 B physical frame and
448 B rounded chain. The previous verdict was B61083, P 0x2d8,
after 74,539 processed instructions. Both records remain with their B.
No completed comparison, claim or checker load was repeated.

Candidate 97401c66548770d882d5e0089321008e0386a22d (unlanded):
Preserve zero-extended ALU32 values in private spill webs.
Production change: kprog/frame_webs.py, two added lines and one replaced
line, plus one current freeze evidence row. AND register/immediate and
logical-right-shift word definitions clear their upper word. Recognizing
that fact lets private storage retain full scalar metadata with identical
values. Unknown-width source copies retain their original layout.
Design sentence: 受保护的 service 把忠实解释器 I 特化到 P.
Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.

The inherited worktree had unresolved conflicts in verifier_shaping.py and
generate_micro_sim_proofs.py from replaying older compiler changes onto a
newer baseline. Their full inherited diff was preserved in
/workspaces/kprog-raw/xframe179/continuation-conflicted.patch. The candidate
keeps the worktree baseline for those paths and changes frame_webs.py only.
Checks passed: three packing cases, three unknown-source cases, 50 concrete
byte/value equivalence cases, and parsing of three compiler modules.
Evidence: continuation-packing-tests.json and instruction-evidence.json.

Counts before -> after (supplied snapshot; no new census or verdict yet):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1263474 started about 2026-12-07T06:57Z. It generates only
request post-0s9h2j with this worktree's gen.py, CPUs 16-19, generation-only
6 GB limit. Guest loads run outside that limit. Expected generation finish
about 07:10Z and load finish about 07:15Z. Outputs:
/workspaces/kprog-raw/xframe179/generation.exit, load.exit, load.json,
bsame.log, claim.log, candidate-layout.json and verdict-summary.log.
The pipeline compares against retained xframe178 B; same retains its verdict.
A different B uses vindex claim; retained/busy stops and reserved permits
one load followed by index add. No checker load has completed this session.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe179; TTL ends about 09:36Z.
Raw output: /workspaces/kprog-raw/xframe179/.

Exact next step: read generation.exit and load.exit/load.json once after
PID 1263474 exits. Summarize a completed verdict with vlog.py. Do not repeat
a completed comparison, claim or load. On named gain land with wt.sh land
xframe179, then record the landed commit and remove consumed scratch.
On refusal map the first instruction and record its processed count next
to B336894 / P 0x3e7 / 416 and B61083 / P 0x2d8 / 74,539; save/drop the
worktree and make the next change at that measured value. On generation
error finish only the missing step. Land or drop before the 3-hour TTL.
Blocker: generation and first-verdict pipeline still running.
