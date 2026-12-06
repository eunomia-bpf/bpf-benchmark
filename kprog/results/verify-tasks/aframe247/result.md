aframe247: measured capture scheduling; saved candidates, no landing.

Commits:
095e9e3865 Co-locate aggregate register storage across native-region boundaries (restore).
b5eb39a54d Select native regions by their live SSA interface (restore).
684c5b72d0 Reuse snapshot loads within their proven memory versions (restore).
c664bc1dda Share stable boundary snapshots through their source stack object (restore).
c2f6c19f23 Expose initialized pointer tables before native-region selection (restore).
5068a8d24e Select a live SSA boundary around shared handler peaks (restore).
28580c72cb Schedule private capture fields around their SSA definitions and uses (+105 production, +60 fixtures, two freeze rows).
4789bb47c2 Preserve equal-address merges while scheduling immutable capture fields (+15/-1 production, +9/-3 fixtures).

Frames entry/helper: 792/304 -> 776/176 B; rounded chain 1120 -> 992 B; live peaks 360/368 -> 360/244 B. Entry resident/spill 446/296 B; helper 16/156 B. Existing repacking embeds 13 objects: frames 728/240 B, rounded chain 992 B, peaks 392/304 B. Capture remains 200 B. Mixed roots at arrayidx428593.sink.i.i.i.sroa.speculated keep the repacked schedule. Forty-seven fixtures x 65536 inputs agree at O0/O2; LLVM verification and debug attachments retained.

Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Twenty manifest requests lack B. No generation, comparisons, claims, loads or new verdicts.

Exact next step: restore all eight commits; start from /var/tmp/kprog-tmp/aframe247/compact.bc. Reduce entry resident storage and the live peak at do.body885908.i.i.i. Prove immutable fields separately from embedded fields with mixed address roots, preserving every possible write; consider rematerializing capture offsets 64 and 120 from fields 128 and 88, or replacing the boundary around the entry witness. Keep one helper and check every rounded chain. When all fit 512 B, integrate the selected modes into gen.py, generate eligible requests beginning post-5VMIVk, compare, claim/load changed B once and land on named gains.

Blocker to generation/landing: rounded chain 992 B exceeds 512 B. No background jobs, claims or guest jobs remain. Raw evidence /workspaces/kprog-raw/aframe247/. Worktree saved and removed.

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-aframe247-20261206T221052Z.
