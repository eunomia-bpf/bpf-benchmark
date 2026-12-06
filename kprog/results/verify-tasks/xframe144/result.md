# xframe144 result

B at e951bb6775fad352698c8587fb01442325afd99d for post-0s9h2j was refused:
16,777,217 processed instructions, first refusal B332914, frame 440+0 bytes,
rounded frame chain 448 bytes. xframe143 completed at 2026-12-06T20:59:49Z.
Its bsame comparison was different; claim exit 1 reserved its first load and
add exit 0 recorded the refusal. That claim and ordinary load were not repeated.
The verification source commit was 42fcceacadeccb063f960d8a1beeaca6b036c403.

One full-run diagnostic capture ran 2026-12-06T21:09:31Z to 21:12:15Z,
including analysis and compression. Its counters cover all 16,777,217 visits;
kernel read failures and out-of-range indices are zero. Two auxiliary entry
probe visits at each of B0 and B1 are recorded separately. The capture is a
diagnostic and preserves the indexed verdict. No background job remains.

The leading individual instruction is B333083 (122,545 visits), whose BTF
source is the stack-position guard at source line 5797, P0x1574. The following
POP starts at B333086 (94,392 visits), source line 5807, P0x157b (`pop rbx`).
Its adjacent B333088 through B333091 each have 94,392 visits. The same epilogue
contains POPs at P0x157c, P0x157e, P0x1580, P0x1582 and P0x1584.
The first refusal B332914 carries the map-lookup call macro at BTF line 5747;
no exact native PC is asserted for that record. Generated arithmetic/move
instructions account for 7,416,976 visits and frame stores for 3,063,018.
The receipt retains complete per-B counters, terminal statistics, BTF evidence,
and the captured log identity. The full-state log remains compressed on PVC.

The candidate chain was recovered in xframe144; 102 frame tests passed.
No new production transformation or B was generated in this task. Candidate
e951bb6775 remains unlanded because the named request gained no acceptance.
Both task worktrees were saved/dropped and reconstructed compiler scratch was
removed. Source commits and raw logs remain. Production lines landed: 0.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Exact next step: recover e951bb6775 in one fresh task worktree on master.
Change the full-width saved-cell read and final POP destination transfer
together for the six measured epilogue POP sites, preserving typed pointer
selection, architectural bytes, stack transitions and retirement. Check the
POP differential tests, generate post-0s9h2j, compare against xframe143's
retained B with bsame.py, and claim/load only a different B once. Keep the
rounded chain <=512 bytes and at most one .text helper. Land only on a named
gain, then generate the remaining refused requests of the recovered cohort.
This task reaches the prompt's measured-cause-and-instruction-evidence endpoint.
No infrastructure blocker remains; the processing limit is the recorded cause.
