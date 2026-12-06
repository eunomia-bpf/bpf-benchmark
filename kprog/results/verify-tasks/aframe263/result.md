aframe263: reduced the measured rounded call chain to 512 B; candidate saved, no landing.

Saved candidate commits:
a8258be808 Continue measured native-region storage candidates
c4e49dae02 Compact alignment of private scalar stack objects

Read aframe262 cut32/cut64 measurements once: 504/24 B (rounded 544 B) and 528/40 B (rounded 608 B). Further 16/32-byte cuts at do.body784364.i.i.i.i.i each give 520/24 B (rounded 576 B). Kept the earlier cut32 input.

Private scalar alignment compaction follows pointer PHIs/selects and retains objects with escaping or observable addresses, arithmetic, atomic or volatile accesses. Four allocations change align 8 to align 1 with their access annotations. Entry/helper frames are 472/24 B, rounded 480+32=512 B. Live peaks stay 280/96 B; entry resident objects stay 253 B. Witness: machine block 11848 / do.body784364.i.i.i.i.i, COPY 19, slot 1468432r. The direct-access-only prototype changed zero objects and is retained as its own 544 B measurement.

All 82 fixtures x 65536 inputs agree before/after at O0/O2; LLVM verification passes. Streaming IR comparison finds exactly 9472 alignment-only changed lines (four allocation lines), no other IR changes. Both inputs retain 278 debug types, 29 subprograms and debug attachments on two functions. Canonical BTF object emission remains part of full generation.

Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total 264/349 -> 264/349.

No complete B, bsame comparison, index claim, stock-checker load or new verdict. The existing generator entry does not yet replay the measured region sequence. The saved source adds a tested optimizer mode; the sequence still needs generator integration before a checked B can be produced. This is a static frame diagnostic, not an acceptance.

Exact next step: Integrate the complete measured region sequence into the task worktree generator before producing post-5VMIVk with its gen.py. The measured input is /var/tmp/kprog-tmp/aframe262/cut32-project.bc; apply --compact-align with the saved c4e49dae02 optimizer to obtain /var/tmp/kprog-tmp/aframe263/aligned2.bc (472/24 B). Reproduction stages are aframe228 compact-v2 -> aframe234 repack/promote -> aframe245 reshape 131072/promote and focused do.body784364.i.i.i/promote -> aframe250 repack/schedule/promote -> aframe252 sink/project-late/scalar-late, focused do.body885908.i.i.i at 128 B, repack/schedule/promote/scalar-late -> aframe257 focused do.body784364.i.i.i.i at 64 B, repack/schedule/promote/scalar-late -> aframe262 focused do.body885908.i.i.i.i at 32 B, repack/schedule/promote/scalar-late -> compact-align. Use the exact recorded commands in those raw stage JSON files; integration must reproduce the 512 B rounded chain through memory typing and final allocation. Then generate only requests still lacking retained acceptance, starting post-5VMIVk, compare retained B with bsame, claim, load each reserved changed B once on Spark, add its verdict, and land on named gains.

No background jobs remain. No external blocker; production sequence integration and its first per-program generation/load remain.
