xframe167 completed the measured-cause step; no production change landed.
B at 6d789e5e7a for post-0s9h2j is refused at B48683: 87,992 processed,
448 B frame/rounded chain, 338,530 slots. Its one load and index add were
completed by xframe166. Verify source 42fcceacadeccb063f960d8a1beeaca6b036c403.
This session performed zero generation, claims, loads, or diagnostics.

B48827 refines iterator R3 to 0..510; packed fp-312 remains 0..0xffffffff.
B48829/B48675 reload that wider interval; B48678 shifts it by three and
B48683 refuses the resulting map access. Recorded scalar ids differ.
The emitted SP branch is line 5947, B49460; B49452 clears fp-360 after
the operand reload at B49441. Full branch visits were not produced:
the ordinary load did not reach the processing-limit diagnostic condition.
Earlier counts remain in instruction-evidence.json next to this verdict.

Counts before -> after, supplied snapshot; no new census:
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Candidate commits (saved, not landed):
492b7540b3 Recover retained compiler lowering for fp-360 native value proof.
a2c4a865e1 Retire unread native RSI values at proven control-flow joins.
6d789e5e7a Retire dead private frame cells before native stack-SP branches.
Saved xframe166: /workspaces/kprog-raw/worktrees-saved/kprog-xframe166-20261207T033116Z/.
Both consumed xframe166 and empty xframe167 worktrees were dropped.
Raw evidence: /workspaces/kprog-raw/xframe167/. No running jobs.

Exact next step: restore the three candidates in a fresh task worktree;
map packed fp-312 lanes in pack_byte_frame_storage, preserve iterator
interval through its reload without new runtime checks, generate the
named refused representative, compare against retained 6d789e5e7a B,
claim changed B, load once when reserved, and add the verdict. Then resume
mapped branch measurements and native proof for R4 (65 forms)/fp-272 (64).
Blocker to the loop-form experiment: the earlier packed-index interval
refusal. No infrastructure blocker. Measured-cause step is complete.
Receipt: kprog/results/verify-tasks/xframe167/README.md.
