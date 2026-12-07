vfhist23 completed: post-x5cCW4 accepted and production change landed.

B generated at 0cdeb5990b9233ccc9e1a3e8a79719fc48064154 was accepted on its first load: 967,689 processed instructions, frames 432+16 B. bsame.py reported different against B at dd71712c729647b8e7da32c359ea25bd68adb2bb. vindex claim returned 1 (reserved), one load ran, and add returned 0. Generation and verification source were both 0cdeb5990b9233ccc9e1a3e8a79719fc48064154. Its production changes landed as 9f01a060be and 48a8601717, with the eight restored prerequisites listed below. The earlier B at dd71712c72 stays recorded as refused after 8,301 processed instructions.

Native evidence: P0x3002 zero extends a 16-bit event_data_map field; the P0x3010/P0x3016 comparison preserves the offset interval 0..27,899 into P0x301c. R15 comes from the map lookup at P0xbb, its native stack store at P0x26b, and reload at P0x2eb7. Prior B9863 reads tag 6 and B9870 stores it at fp-60; its word reload loses that interval, allowing a tag-4 path that reads fp-400. B42 initialized fp-400 from an unspecified entry scalar. This scalar is separate from the bounded native offset and receives no asserted interval.

The lowering proves upper words zero from concrete reaching physical-register definitions before widening private word spill webs. Full-width private storage preserves the low word and its interval. Three word webs were widened, with main and helper frames unchanged at 432 and 16 B. Nine focused cases passed, including unknown wide sources, pseudo-instructions and mixed predecessor definitions. No new runtime check or refusal was added.

Landed commits:
8c7a785f7d Place disjoint helper cells in packed frame tail padding
a2502fcf41 Rematerialize exact 32-bit private spill constants
23f7b4b4b1 Carry exact word spill recipes across predecessor blocks
3edba9878d Preserve path values in zero-extended private tag spills
48d7ec8c0a Widen proven tag value webs before frame placement
9f13f62177 Track implicit source liveness operands in private tag copies
a1fdcf36bf Rematerialize singleton map-value tags in native instruction lowering
bc3d9fe864 Rematerialize proven singleton register tags at instruction entries
9f01a060be Preserve zero-extended private word spill values at full width
48a8601717 Restrict full-word spill proof to concrete zero-extending instructions

Counts before -> after (inherited retained totals plus this named acceptance; no census): named Tracee 0/1 -> 1/1; Tracee 75/95 -> 76/95; Tetragon 18/38 -> 18/38; OTel 6/6 -> 6/6; total 99/139 -> 100/139.

Next step: the coordinator census can incorporate this landed acceptance and assign the next refused request. This named request needs no regeneration or reload. Blockers: none. No background job remains. wt.sh land removed the task worktree. Compiler intermediates in /var/tmp/kprog-tmp/vfhist23 are removed after evidence collection; retained B, logs, results and evidence stay under /workspaces/kprog-raw/vfhist23 and this receipt.
