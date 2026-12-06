aframe182 completed the measured-cause endpoint; production changes zero.
Named counts: Tracee post-HZ4h1r 0/1 -> 0/1.
Retained 6b88f118bf: refused B11999/P0x2664, processed 16777217, frame 488 B. Existing capture: B7559/P0x133c, 126 records, 63 classes.
Mapped fp-160 nibble 7 to native saved slot 15 (-168), fp-168 nibble 2 to slot 2 (-272). Both dead at P0x12e8/P0x133c; both packed words retain live sibling tags, so clearing either whole word would discard live state.
Projection clearing only these two dead nibbles: 63 -> 63 classes. Removing the 17 fields with no direct B reads as an additional diagnostic projection leaves 28 classes; indirect frame accesses remain an open proof obligation. Every nonzero retained BTF source line matches: 4693/4693; 166 line-zero records remain explicitly unmapped.
Newer already-indexed B aa16b20cc8 (aframe180): canonical B different; refused B22095, processed 16777217, frame 480 B. No verdict is replaced. This task generated/loaded/captured nothing.
Exact next step: inspect for an existing diagnostic of the indexed aa16b20cc8 B; if none, capture it once and map B22095 and the P0x133c entry. Analyze live native slot 6/P0x1508 plus P0x166c/P0x17ec/P0x1ae8/P0x1bc8 representative and interval uses before any normalization. Then generate only a proved semantics-preserving candidate, bsame/claim/load changed reserved B once and land on gain.
Blockers: no operational blocker; acceptance and remaining lifetime reduction open. Background jobs: none. Task worktree dropped.
Receipt: kprog/results/verify-tasks/aframe182/README.md. Raw: /workspaces/kprog-raw/aframe182/.
