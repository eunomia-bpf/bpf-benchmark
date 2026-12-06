No production commit. Evidence receipt: bcf5522f7014d01b29cf4c6fa969ee2d1dd954cc Record Tracee diagnostic suffix coverage and repeated-state instruction groups.
Counts: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.

Collected the existing diagnostic, verified B identity and 4,328 generated-C source records, and recorded counts across all 32,917 static instruction slots. The retained suffix contains 787,174 records at 11,157 distinct B indexes. Its 1 GiB circular buffer overwrote earlier records; full-run counters cannot be recovered from this archive. The original B at 5a67c1f398 remains refused at 16,777,217 processed instructions, B31566 / P0x34b8, frame 360 B.

Measured suffix groups: packed-tag updates 202,544 visits; five indexed copy sites 125,462 combined. P0x3aa4 has 39,938 visits; P0x3aa8 24,294; P0x3a94 23,992; P0x3a90 19,534; P0x3a80 17,704. At B32228, R4/fp-208 have 11 sampled interval forms after scalar IDs are removed; B32275 R6 has 20 sampled values. These are suffix observations, not full-run rankings.

Blocker: full-run instruction counters are absent after circular-log overwrite. No candidate was generated or loaded. No production change landed. The managed inspection worktree was saved and removed. Transfer server 393050 was stopped after its command line was checked and collection completed. No background PIDs remain.

Exact next step: restore the saved dead-tag chain onto current master in a managed worktree, reconcile its layout with the landed saved-context/link layout, and implement one frame-neutral candidate covering packed-tag updates and indexed partial copies without changing native semantics. Generate only post-xKDiTz, compare against retained e9ed73f4 B with bsame.py, claim the changed B, load it once in a 16 GiB guest outside the generation memory limit, record the verdict, and land on named-request gain. Preserve earlier verdicts. Full-run counters on the next changed B need collection before ring-buffer overwrite.

Raw evidence: /workspaces/kprog-raw/agenerr122/; source archive: /workspaces/kprog-raw/agenerr121/agenerr121-diagnostic-result.tar.gz.
