aframe257: saved scalar-promotion candidate; no landing.

515a509880 Restore measured native-region storage and capture scheduling candidates
81e5bdd251 Recreate pure address projections close to their uses
6cdc3aa21f Rematerialize constant scalar operations beside their uses
98e1c56d1b Allow measured SSA interface allowances for focused region selection
16a74eec27 Group private capture fields by alignment
c7745956d1 Promote private scalar storage after late rematerialization

Frames: aframe252 retained 576/96 B (672 B chain); completed narrow boundary 560/56 B (640 B); final cleanup 544/56 B (608 B). Entry peak 280 B, helper peak 120 B. New candidate has 71 fixtures x 65536 inputs agreeing at O0/O2; LLVM verification passes. Debug types 278 and subprograms 27 are retained; both functions retain debug attachments. No complete B, comparisons, claims, loads or new verdicts.

Counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total 264/349 -> 264/349.

Exact next step: Read cut64-stages.json / cut96-stages.json and their complete frame/live outputs once, keeping the smallest rounded chain against final.bc (608 B). Restore the six saved commits in a fresh task worktree. The cut drivers select do.body784364.i.i.i.i at 64/96-byte interfaces from aframe252/narrow-project.bc, then repack, schedule, promote, and run scalar-late with cleanup. Continue from the measured smallest typed input. When every rounded chain fits 512 B, integrate its exact measured sequence into generation, generate eligible requests starting post-5VMIVk, compare bsame, claim, load each reserved changed B once, index verdicts, and land on named gains.

Blocker: smallest completed rounded chain 608 B exceeds 512 B. Current selected intermediate /var/tmp/kprog-tmp/aframe257/final.bc. The remaining entry witness is machine block 11989 / do.body784364.i.i.i.i, COPY opcode 19, slot 1478928r; 16 PHI and six INLINEASM definitions are live.

- cut64: driver 584387, child 584391 (reshape); expected 2026-12-06T23:19:00Z; outputs /workspaces/kprog-raw/aframe257/cut64-stages.json, /workspaces/kprog-raw/aframe257/cut64-frames.log, /workspaces/kprog-raw/aframe257/cut64-live.log
- cut96: driver 584388, child 584390 (reshape); expected 2026-12-06T23:19:00Z; outputs /workspaces/kprog-raw/aframe257/cut96-stages.json, /workspaces/kprog-raw/aframe257/cut96-frames.log, /workspaces/kprog-raw/aframe257/cut96-live.log

Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-aframe257-20261206T231617Z. The worktree was removed within its three-hour TTL.
