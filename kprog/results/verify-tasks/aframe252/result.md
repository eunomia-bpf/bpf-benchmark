aframe252: saved entry-liveness and aligned-capture candidates; no landing.

33365034ed Restore measured native-region storage and capture scheduling candidates
d73350bad3 Recreate pure address projections close to their uses
405af18c58 Rematerialize constant scalar operations beside their uses
a61b6074bb Allow measured SSA interface allowances for focused region selection
f83d2cd5f2 Group private capture fields by alignment

Frames: 728/192 -> 576/96 B; rounded chain 928 -> 672 B. Capture 200 -> 168 B; entry live peak 392 -> 276 B. Final 70 fixtures x 65536 inputs agree at O0/O2; LLVM verification passes. No new B, comparisons, claims, loads or verdicts.

Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349.

Exact next step: read the wide and narrow boundary stages/frames/live outputs once complete; compare complete rounded chains against layout-scalar.bc (672 B), restore the five commits above, and reduce resident storage/liveness at do.body885908.i.i.i. Best completed input: /var/tmp/kprog-tmp/aframe252/layout-scalar.bc. Generate eligible requests starting post-5VMIVk only after all rounded chains fit 512 B, then bsame, claim, single load and land on named gains.

Blocker: rounded chain 672 B exceeds 512 B. Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-aframe252-20261206T225231Z.

- wide: driver 537496, current child 539499 (reshape), expected finish 2026-12-06T22:53:55.586514+00:00; outputs /workspaces/kprog-raw/aframe252/wide-stages.json, /workspaces/kprog-raw/aframe252/wide-frames.log, /workspaces/kprog-raw/aframe252/wide-live.log.
- narrow: driver 543273, current child 543274 (reshape), expected finish 2026-12-06T22:56:04.439479+00:00; outputs /workspaces/kprog-raw/aframe252/narrow-stages.json, /workspaces/kprog-raw/aframe252/narrow-frames.log, /workspaces/kprog-raw/aframe252/narrow-live.log.
