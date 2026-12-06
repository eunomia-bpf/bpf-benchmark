aframe245: saved two compiler candidates; measured cause remains stack storage.

Commits:
1d71d2f078 Co-locate aggregate register storage across native-region boundaries (restore).
1454f967fb Select native regions by their live SSA interface (restore).
1ef7751399 Reuse snapshot loads within their proven memory versions (restore).
b47f9539e7 Share stable boundary snapshots through their source stack object (restore).
56cd252ce4 Expose initialized pointer tables before native-region selection (+11 production, +59 fixtures, two freeze rows).
7d14075230 Select a live SSA boundary around shared handler peaks (+22/-5 production, +41/-1 fixture lines).

Capture field 1 contains the 31-slot __a64_tag_cells table; constant slot 9 contains __a64_x9_tag. Ordinary SROA after inlining removes the table and exposes the original pointee. The explicit snapshot planner selects zero shared snapshots; no old memory versions are treated as interchangeable without proof.
Frames entry/helper: 2136/64 -> 1272/192 -> 792/304 B; rounded chains 2208 -> 1472 -> 1120 B. Live peaks: 736/132 -> 368/276 -> 360/368 B. Final resident/spill bytes: entry 462/296, helper 16/280. Entry witness do.body885908.i.i.i, COPY, slot 1582848r; helper do.body784364.i.i.i, COPY, slot 14000r. Largest entry object 200 B. Thirty-nine fixtures x 65536 inputs agree at O0/O2; LLVM verification passes; debug types remain 278, with both function attachments retained.

Application counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Twenty manifest requests still lack B. The rounded chain is above 512 B; complete B generation, canonical BTF, bsame, claims, loads and landing were not reached.

Exact next step: restore the six commits and reduce the final 200-byte capture, resident objects and live spills at the two witnesses, folding additional regions into the existing helper or selecting a replacement after inlining. Keep one helper in .text. The focused --reshape-at mode was measured explicitly; gen.py still selects normal --reshape. After every rounded chain fits 512 B, integrate the selected lowering, generate eligible requests starting post-5VMIVk, compare with bsame.py, claim and load each reserved changed B once, record verdicts, and land on named gains.

No background jobs, guest jobs or claims remain. Raw evidence: /workspaces/kprog-raw/aframe245/.

Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-aframe245-20261206T214849Z.
