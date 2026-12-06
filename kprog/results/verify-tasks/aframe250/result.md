aframe250: field-specific capture proofs; saved candidates, no landing.

92fca13ff8 Co-locate aggregate register storage across native-region boundaries (restore).
3acb92b40e Select native regions by their live SSA interface (restore).
c3125e0c21 Reuse snapshot loads within their proven memory versions (restore).
0718580cdd Share stable boundary snapshots through their source stack object (restore).
42a62ee80a Expose initialized pointer tables before native-region selection (restore).
230fc5b7cf Select a live SSA boundary around shared handler peaks (restore).
300e5b9734 Schedule private capture fields around their SSA definitions and uses (restore).
b73dda7f7f Preserve equal-address merges while scheduling immutable capture fields (restore).
6fda5b2f6b Schedule immutable capture fields independently of mixed addresses (+31/-14 production, +73/-1 fixtures, two freeze rows).
dd367296ea Rematerialize capture casts and constant address projections (+47/-7 production, +76 fixtures).

Frames: 728/240 -> 728/192 B; rounded chain 992 -> 928 B. Rematerialization: 712/200 B, chain 960 B, capture 200 -> 184 B. Entry live peak remains 392 B at do.body885908.i.i.i; nonrematerializable spill lower bound 304 B. 61 fixtures x 65536 inputs agree at O0/O2. LLVM verification and debug inventories retained.

Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Twenty manifest requests lack B. No new B, comparisons, claims, loads or verdicts.

Exact next step: Read recut3-stages.json, recut3-frames.log and recut3-live.log after the detached boundary measurement completes. Compare its complete rounded chain with the 928-byte field-scheduled candidate. Restore the ten commits listed below in one task worktree. Start from /var/tmp/kprog-tmp/aframe250/repacked-compact.bc for the selected scheduling candidate. Reduce the entry peak at do.body885908.i.i.i and the 179 bytes of resident storage outside its capture; its nonrematerializable spill lower bound is 304 bytes. Keep one helper and measure every rounded chain. Once all chains fit 512 bytes, integrate the selected modes into gen.py, generate eligible requests beginning post-5VMIVk, compare with bsame.py, claim and load each reserved changed B once, and land on named gains.

Blocker: rounded chain 928 B exceeds 512 B. Detached boundary driver PID 497459, current repack PID 505216. Expected finish about 2026-12-06 22:31 UTC, based on aframe245's 303-second focused selection plus frame/live measurement. Outputs: /workspaces/kprog-raw/aframe250/recut3-stages.json, recut3-frames.log, recut3-live.log; compiler intermediate /var/tmp/kprog-tmp/aframe250/recut-compact.bc. Later stages use scratch executables and inputs, so removal of the source worktree does not stop them.

Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-aframe250-20261206T222726Z.
