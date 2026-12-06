aframe241: saved compiler candidates; no landed gain.

Commits:
7b542608d2 Co-locate aggregate register storage across native-region boundaries (restores ae7ff04e8d).
ce69df4871 Select native regions by their live SSA interface (restores d2b501dae1).
b6a924fce7 Reuse snapshot loads within their proven memory versions (+25 production, +36 fixture lines, two freeze rows).
1b3c64aa7f Share stable boundary snapshots through their source stack object (+108/-10 production, +44 fixture lines).

Kept d2b501dae1's native partition. The changed input removes 247 loads. Frames: entry 2152 -> 2136 B, helper 64 -> 64 B, rounded chain 2240 -> 2208 B. Entry peak live storage 740 -> 736 B; helper 132 -> 132 B. Final resident/spill bytes are entry 1215/716, helper 0/64. Entry witness: do.body3250986.i.i, slot 21177968r, MOV_ri; helper witness: do.body3164350.i.i.i, slot 3328r, COPY. Thirty-three fixtures × 65536 inputs agree at O0/O2. LLVM verification passes; debug types 278 -> 278 and both defined function attachments remain.

The 45 focused boundary loads are 45 distinct addresses/versions. BasicAA+MemorySSA proves zero unchanged at the boundary; all queries reach i8 store definition 114051 in if.end2261299.i.i.i via %102621. Pointer provenance: %102621 load -> %arrayidx2227185.i.i.i GEP -> %69731 load -> %69730 GEP -> capture %1. This is alias-analysis evidence, not an assertion that every field changes.

Application counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Twenty requests still lack B. Rounded chain exceeds 512 B; generation of complete B, bsame comparison, claims, loads and landing were not reached.

Exact next step: restore all four saved commits, trace %69731's capture-field initialization and %arrayidx2227185.i.i.i's pointer-table indexing, and expose only pointer-table contents proven by initialization/memory versions so the tag store can be distinguished from scalar snapshot slots. Preserve other snapshots. Measure frames and live peaks once on the changed input, including do.body3250986.i.i. After all rounded chains fit 512 B, generate eligible requests starting post-5VMIVk, bsame, claim and load each reserved changed B once, record verdicts, and land on named gains.

Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-aframe241-20261206T212111Z.
Raw evidence: /workspaces/kprog-raw/aframe241/.

The final committed source regenerates the exact measured compact typed input (SHA256 fab72a0bb33c8124e4a2965c65a5af7af414351f903a2b92cfffe8d616bf88b3); final-source.json records the comparison. No task jobs remain active.
