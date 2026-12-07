xframe167 completed the candidate verdict and instruction-cause step.

The retained post-0s9h2j B at 6d789e5e7a was different from ff1588f7e2
according to xframe166's bsame comparison. Its reserved claim received
one stock-checker load, recorded as refused and added to the shared index.
The first refusal is B48683 after 87,992 processed instructions, for an
unbounded map-value access. The frame and rounded call chain are 448 B;
B contains 338,530 instruction slots. Verification source is
42fcceacadeccb063f960d8a1beeaca6b036c403. This session generated no B
and performed no claim, load, or diagnostic.

The final instruction trace shows the iterator's range refinement and
its loss across packed storage. B48648 masks the captured count to 4095;
B48666 shifts it by three for the iterator end. B48818 obtains the index.
B48821..B48826 combine it with the other half of fp-312 and store it.
On B48827's taken comparison, R3 has interval 0..510 and R9 1..511,
while fp-312 has interval 0..0xffffffff. B48829 reloads the wider value;
B48675 reloads it in the body. B48678 shifts that value by three, leaving
0..0xfffffff8; B48682 adds the result to heap_ro_zero (16384 bytes), and
B48683 is refused. instruction-evidence.json retains these instruction
annotations and their BTF source mappings. The bounded operand and the
packed reload carry different recorded scalar identities (4299, 4300).

The stack-SP native P0x1577 annotation maps to generated line 5947,
starting at B49443. B49441 reloads the SP operand into R7, B49452 clears
fp-360, and B49460 compares R7 with -184. The selected dead-cell store
is emitted after the operand reload and before its conditional branch.

Retained measurements remain with their generating commits:
30582e4bc4: chain 480 B; head B543 has 5 header and 16,687,008 body
visits; line 5797 has 2,417,010 visits; B329160/B329161 each 142,282.
ff1588f7e2: chain 448 B; head B573 has 5 header and 16,688,448 body
visits; line 5871 has 1,695,408 visits; B331592/B331593 each 168,452.
6d789e5e7a: chain 448 B; loop and line 5947 visit totals are unavailable.
Its ordinary load ended at the interval refusal, so the processing-limit
condition for the separate diagnostic did not hold. measured-branch.json
was consequently never generated; these missing totals are not zeros.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

No production change landed. Candidate commits 492b7540b3, a2c4a865e1,
and 6d789e5e7a remain saved under
/workspaces/kprog-raw/worktrees-saved/kprog-xframe166-20261207T033116Z/.
The consumed xframe166 worktree and empty xframe167 worktree were dropped.
No job remains running. The measured-cause completion condition is met.

Exact next step: restore those three candidates in a fresh task worktree;
map fp-312's two lanes in pack_byte_frame_storage and keep the iterator
index's refined interval through the body reload. Preserve the native
copy iteration count and memory operations, adding no runtime checks.
Generate only the named refused representative with a 6 GiB generation
limit, compare to retained 6d789e5e7a B, claim changed B and load a reserved
B once outside that limit. Record its verdict. After this early interval
refusal is resolved, measure the mapped stack-SP branch if the resulting
B reaches the processing limit, then inspect the previously measured
next forms R4 (65) and fp-272 (64) using native-value lifetime proof.
