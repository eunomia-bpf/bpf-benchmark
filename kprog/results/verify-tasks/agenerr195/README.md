Tracee post-xKDiTz: consumed-capacity candidate diagnostic

Candidate ce148f32982bddb5c75a55a8a38d68a0d3321f4d remains refused: B45576, native copy-loop label P0x40fc (preceding native subtraction P0x40f8), processed 16,777,217; predecessor beccfc5588: B41166 / P0x3bf0 / 16,777,217. Rounded call chain 448 B. The ordinary load is retained and was not repeated. Generation and verification source: ce148f32982bddb5c75a55a8a38d68a0d3321f4d.

Diagnostic state: complete. Total head visits [1244, 1230, 1202, 1165, 1033, 1022]. Heaviest heads [{'B': 46465, 'P': '4290', 'visits': 72, 'varying_native_cells': {'fp-8': 2, 'R0': 2, 'fp-368': 3, 'R8': 3}}, {'B': 45518, 'P': '40fc', 'visits': 71, 'varying_native_cells': {'fp-8': 2, 'R0': 2, 'fp-360': 3, 'R8': 3}}, {'B': 47403, 'P': '43ac', 'visits': 68, 'varying_native_cells': {'fp-8': 2, 'R0': 2, 'fp-360': 3, 'R8': 3}}].

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their counts; none generated or loaded.

No new production candidate was made before the measurement. The task worktree was saved and dropped; its restoration of ce148f3298 is retained under /workspaces/kprog-raw/worktrees-saved/kprog-agenerr195-20261207T211101Z. Predecessor server 2009614 has exited. The capture server stops automatically after collection.

NEXT: Read loop-head-evidence.json, select the next measured native value at the heaviest head, and implement its exact representation with native flags retained in a fresh task worktree. Generate only post-xKDiTz, compare with the retained agenerr194 B using bsame.py, record frames, and use vindex before the first load of a different B. Land only on the named gain.
Blocker: The named request remains refused.
