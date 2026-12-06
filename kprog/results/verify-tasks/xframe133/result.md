# xframe133 measured cause

Completed the retained xframe132 counter analysis once. Request post-0s9h2j B at
59c0f1c9bb remains refused at B434968 / P0x1553 after 16,777,217 processed
instructions. The diagnostic and ordinary load have identical processed, limit,
state, frame, and final-instruction statistics. Frames 488+0 round to 512 bytes;
the retained object has 447,698 slots. Verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.

Counter accounting: 16,777,221 raw visits minus four auxiliary entry-probe visits
equals 16,777,217 target visits. Both observer error counters are zero.
The complete count tables and BTF records are retained beside this receipt.

Measured sites (disjoint visit groups):

| Lowering site | Visits | Share |
| --- | ---: | ---: |
| exact_native_epilogue_1577_1585 | 4,605,179 | 27.449% |
| unmatched_generated_lines_5400_5450 | 4,214,971 | 25.123% |
| outlined_retirement_helper | 2,523,441 | 15.041% |
| other | 2,366,854 | 14.108% |
| exact_native_calls_1553_1563 | 2,106,522 | 12.556% |
| exact_native_epilogue_8d1_8d5_8d6 | 960,250 | 5.724% |

The first epilogue group, unmatched generated lines 5400–5450, and outlined
retirement helper together account for 11,343,591 visits (67.613%).
The helper's recorded lines 858–859 are its word loop and retired-word write.
B446141–B446145 each receive 319,764 visits except B446145 with 364,465.
The mapped epilogue is P0x1577 add-SP followed by P0x157b–P0x1585 pops/return.
The unmatched generated region records deferred-pop and return-value-read
operations; it is kept separate from exact native attribution.

Attribution gap: 8,299,498 visits (49.469%) have no exact native mapping.
At B435174 the recorded generated line 5415 contains deferred pop RBX,
while reconstruction line 5415 contains a different operation; the identical
recorded text occurs at reconstruction line 5413. B435117 and B435178
have offsets of eight lines. Repeated pop operations make nearest-text matching
insufficient to identify the corresponding native site. Instruction evidence
preserves both the recorded text and the reconstruction text. The measured-cause
completion condition is met; this attribution gap prevents a sound native-site
candidate from this reconstruction.

This session generated no new B, made no production change, and performed zero
ordinary or diagnostic loads. The predecessor's indexed verdict stays with B at
59c0f1c9bb. vlog.py was run on the diagnostic summary log; its bounded-log output
omits terminal fields. The retained full-state terminal and ordinary log supply
the matching statistics recorded here. No worktree or background job remains
from this task. The predecessor diagnostic finished with exit 0. The completed reconstruction
intermediate /var/tmp/kprog-tmp/xframe132/reconstructed.c (451,928 bytes) is
removed after its mismatch excerpts are retained in instruction-evidence.json.

Counts before -> after (supplied application counts; no census):
Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116;
Tracee named 0/19 -> 0/19, application 132/165 -> 132/165.

Exact next step: recover the exact generated-source line mapping of B at
59c0f1c9bb from its retained BTF and matching generator inputs, explaining the
line mismatches at B435117/B435174/B435178. Do this without regeneration or
loading of the retained object. Then restore the saved lowering chain in a
fresh task worktree and implement one semantic-preserving candidate for the
measured epilogue/retirement operations together. Generate post-0s9h2j only,
compare with bsame, claim and load changed B once, and land on a named gain.
The rest of the still-refused named set follows that gain. Blocker: exact
native attribution for the measured generated epilogue operations.
