# aframe250: field-specific capture proofs and rematerialization

Saved compiler candidates on base master 8145b38db6. No landing or new request verdict. Both changes follow kprog/docs/design.md's faithful (no-sanitization) interpreter sentence and operate before static checking.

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

The field-specific proof closes the caller and helper capture-address graphs and enumerates every capture-relative offset through constant projections and address merges. Mixed accesses retain their original locations and all their possible writes participate in overlap checks. A unique exact initialization with no overlapping caller read or other write can be scheduled independently of mixed embedded fields. Nonconstant projections, address escapes, volatile accesses and unbounded or overflowing offsets retain the original schedule. The measured repacked capture schedules 12 stores and 71 uses.

The explicit --repack-remat mode recreates pure captured casts and constant projections from other captured SSA operands. It preserves source memory reads and their captured values. Dependency order is independent of capture field order. Synthetic clones carry no caller subprogram location. The measured input removes the two derived fields identified by aframe247; capture size becomes 184 bytes.

| Candidate | Entry/helper frames B | Rounded chain B | Entry/helper live peak B | Entry resident/spill B | Helper resident/spill B |
|---|---:|---:|---:|---:|---:|
| Retained aframe247 scheduled | 776/176 | 992 | 360/244 | 446/296 | 16/156 |
| Retained aframe247 repacked | 728/240 | 992 | 392/304 | 379/328 | 16/216 |
| Field-specific scheduling | 728/192 | 928 | 392/260 | 379/328 | 16/172 |
| Rematerialization and scheduling | 712/200 | 960 | 392/268 | 363/328 | 16/180 |

The selected measured candidate is field-specific scheduling at 928 rounded bytes. Its entry witness remains machine block 13170, do.body885908.i.i.i, COPY, slot 1551072r, with 392 live bytes in 52 registers. Its fixed-schedule nonrematerializable spill lower bound is 304 bytes. The helper witness is block 101, do.body784364.i.i.i, COPY, slot 14352r, with 260 live bytes in 33 registers and a 172-byte nonrematerializable spill lower bound. frame-detail.json records every resident object and both rematerialization witnesses.

All 61 fixtures agree over 65536 inputs at O0 and O2. Cases include mixed external roots, different capture offsets, cyclic PHIs, partial overlapping stores, escaping addresses, volatile observations, chained rematerialization, uncaptured operands, changed source memory and distinct debug subprogram scopes. LLVM verification passes for both completed measurements. DebugInfoFinder retains 238 types and 26 subprograms on the original and both changed inputs; both defined functions retain their subprogram attachments. Complete B generation and canonical BTF emission were not reached.

The initial rematerialization measurement stopped at LLVM verification with a caller debug location attached to a synthetic helper clone. The corrected source removes that location and adds the debug-scope fixture; remat2 and final stage logs retain the successful checks. The initial recut driver selected a missing intermediate and returned 2; a second driver recorded its correct input but ended before producing a stage result. recut3 is the separately logged boundary attempt. No request B or verifier load arose from these attempts.

Inherited application counts before -> after: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 139/169 -> 139/169; total 263/349 -> 263/349. Twenty manifest requests still lack B. No request regeneration, bsame comparisons, index claims, guest loads or new verifier verdicts occurred. The completed rounded chains exceed 512 bytes.

Exact next step: Read recut3-stages.json, recut3-frames.log and recut3-live.log after the detached boundary measurement completes. Compare its complete rounded chain with the 928-byte field-scheduled candidate. Restore the ten commits listed below in one task worktree. Start from /var/tmp/kprog-tmp/aframe250/repacked-compact.bc for the selected scheduling candidate. Reduce the entry peak at do.body885908.i.i.i and the 179 bytes of resident storage outside its capture; its nonrematerializable spill lower bound is 304 bytes. Keep one helper and measure every rounded chain. Once all chains fit 512 bytes, integrate the selected modes into gen.py, generate eligible requests beginning post-5VMIVk, compare with bsame.py, claim and load each reserved changed B once, and land on named gains.

Detached boundary driver PID 497459, current repack PID 505216. Expected finish about 2026-12-06 22:31 UTC, based on aframe245's 303-second focused selection plus frame/live measurement. Outputs: /workspaces/kprog-raw/aframe250/recut3-stages.json, recut3-frames.log, recut3-live.log; compiler intermediate /var/tmp/kprog-tmp/aframe250/recut-compact.bc. Later stages use scratch executables and inputs, so removal of the source worktree does not stop them.
Raw evidence: /workspaces/kprog-raw/aframe250/.
