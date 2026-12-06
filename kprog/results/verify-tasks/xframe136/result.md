# xframe136 result

Candidate 8664eae1958bc504b72c4ed2f90e4a60e13d82d4 — Retire aligned epilogue metadata once after its final read.
This recovers e51c40754c on current master and adds one final tag-prefix
retirement for aligned monotone epilogues. Every POP transfer, arithmetic
flag update, saved return read and byte retirement remains. Unaligned
origins keep per-step tag retirement. All 217 recovered tests pass, including
the production-macro host comparison under undefined-behavior instrumentation.
No candidate has landed yet.

The xframe135 diagnostic completed with exit 0. Its 524,288 instruction
counter slots cover all 444,719 B slots (maximum visited B444718).
Kernel-read failures, out-of-range indices and shared-bucket visits are 0;
shared-bucket fraction is 0%. The 16,777,221 raw visits include four auxiliary
entry-probe visits; the target total is exactly 16,777,217. Full-state
terminal statistics match the retained ordinary load: processing limit,
B69701, frames 464+0 bytes, rounded chain 480 bytes, 81 maximum states per
instruction, 859,729 total states and 917,581 peak states.

Largest mapped sites: P0x1563 map lookup 2,100,574 visits; P0x1553 map lookup
1,772,776; P0x1584 POP RBP 1,359,405; P0x157c POP R12 1,282,560; P0x157b POP
RBX 1,277,967. P0x1577..0x1585 epilogue sites account for 8,252,057 visits
(49.1861%). Unmapped source records account for 2,557,105 visits (15.2415%).
No source meaning is assigned to unmapped records. The candidate reduces
repeated metadata prefix retirement across those disjoint POP reads.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
B at a307b24f61 keeps its indexed refusal. The completed diagnostic adds
instruction evidence only, with no new indexed verdict.

Generation/load pipeline PID 257873 started at 2026-12-06T19:10:20Z;
expected completion about 19:25Z. Outputs are
/workspaces/kprog-raw/xframe136/{generation.exit,gen,bsame.log,claim.log,
load.json,verdicts,load.exit,pipeline.finished}. Generation alone is limited
to 6 GiB. The guest runs outside that limit. The worktree remains at
/var/tmp/kprog-worktrees/kprog-xframe136 while its pipeline uses it; its TTL
expires about 22:06Z. No other background job was started by this task.

Exact next step: when pipeline.finished exists, inspect load.json and run
coordinator/tools/vlog.py on the new checker log. The driver compares against
the retained a307b24f61 B with bsame.py before claiming; same keeps its refusal;
claim exits 0 retained and 3 busy skip loading, 1 reserved loads exactly once
and adds its verdict, and 2 records an input/index error. Check the generated
frame chain is at most 512 bytes. On a named gain run wt.sh land xframe136,
then generate the other still-refused named requests from the recovered
52-request list. Otherwise preserve the new refusal and candidate commit,
save/drop the worktree with wt.sh drop xframe136, and use the new first
refusal and instruction evidence for the next task. If generation exceeds
this estimate, preserve PID/output state for the continuation; no rerun.

The only unfinished step is the running generation and its conditional
first checker load. No implementation or publishing blocker is recorded.
