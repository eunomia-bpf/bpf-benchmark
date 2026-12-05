# atetframe8 paired-load tag frame

Completed the frame-cause alternative for the sixteen named arm64 Tetragon requests. The cohort retains 0/16 accepted and 16 prior refusal records, before and after. The new candidate has no checker verdict. Zero checker loads and zero claims.

Candidate 8ef3a1ebda carries both full provenance bytes in one 32-bit temporary across the paired-load merge. It includes the saved range, helper-position, and release-position prerequisites on base 5c652e864f. Production delta: +68/-13 across three files; freeze records: +3. The design sentence followed is the faithful target-ISA interpreter with no inserted checks in kprog/docs/design.md. Source byte accesses, per-slot tag routing, and both register writes remain in their existing sequence.

Two representative B were generated from the task worktree, using its kprog/verify at 5c652e864f. Both compare different from retained 63fa188a2d with bsame.py. Frames: post-JJoagQ 640 -> 848 B; post-BZEDvA 640 -> 848 B. Each generated B was inspected offline; neither fits the 512-byte frame. The other fourteen requests retain their records without generation or loading. The initial packed generation recorded two declaration errors and produced no B; packed2 contains the completed generation (425.0 s and 414.4 s).

The deepest slots are eight-byte slot 510 / post-frame slot 78 for post-JJoagQ, and slot 515 / post-frame slot 78 for post-BZEDvA, both at -848. They carry, respectively, the byte index and provenance word index for the second word of source stp xzr,xzr,[sp,#40], reused at strh w9,[sp,#48]. The source store PCs are 0x5e4 / 0x634; the later halfword-store PCs are 0x6a4 / 0x6f4. deepest-values.json contains the reaching machine definitions; frame-origins.json contains their source locations and all deepest B accesses. The generated source stack bias is 288 bytes.

Raw records, B, logs, and analysis scripts: /workspaces/kprog-raw/atetframe8/. The saved candidate is /workspaces/kprog-raw/worktrees-saved/kprog-atetframe8-20261205T061555Z. The task worktree was removed after saving; no production change landed. Generation and analysis completed with exit status 0. No background job remains.
