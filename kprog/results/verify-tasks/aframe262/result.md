aframe262: saved local-projection placement candidate; no landing.

Commits saved in the repository object store:
c19d1755a8 Continue measured native-region storage candidates
e386c9125f Place pure projections beside local uses

The completed aframe257 cut64 gives entry/helper frames 520/40 B, rounded chain 608 B; cut96 gives 560/56 B, rounded chain 640 B. Kept cut64-project.bc as the smallest completed chain (tied with aframe257 final.bc, with a smaller entry frame). Local-use placement and its immediate-use refinement both retain 520/40 B, rounded chain 608 B. Live peaks stay 292/112 B. The entry has 253 B of resident objects. Its peak witness is machine block 12839 / do.body885908.i.i.i.i, COPY opcode 19, slot 1582672r (baseline 1582272r).

All 72 fixtures x 65536 inputs agree at O0/O2; LLVM verification passes. Baseline and candidate retain 278 debug types, 28 subprograms, and debug attachments on both functions. The candidate adds no runtime guard and keeps pure SSA projection operands and debug locations. The worktree was saved and removed within its three-hour TTL.

Counts before -> after (no new verdicts): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total 264/349 -> 264/349. No complete B, bsame comparison, claim, or checker load: the measured chain remains 96 B over 512 B.

Exact next step: Read aframe262/cut32-stages.json and cut64-stages.json after completion, then their frame/live logs. These cuts start from aframe257/cut64-project.bc and focus do.body885908.i.i.i.i with 32/64-byte interfaces; each driver then repacks, schedules, promotes, and applies scalar-late. Keep the smallest complete chain against 608 B. Restore c19d1755a8 and e386c9125f in a fresh task worktree only if continuing this candidate; generated cuts use their optimizer-region binary under /var/tmp/kprog-tmp/aframe262. If no cut gains, use the resident-object and witness evidence to reduce storage rather than repeating local placement. Once every rounded chain fits 512 B, integrate the measured sequence, generate eligible requests starting post-5VMIVk, compare bsame, claim and load each reserved changed B once, add verdicts, and land on named gains.

Pending background jobs (outputs and exact stages are in pending-jobs.json):
- cut32: driver 622945, child 622946; expected by 2026-12-06T23:36:45.721321+00:00; /workspaces/kprog-raw/aframe262/cut32-stages.json; /workspaces/kprog-raw/aframe262/cut32-frames.log; /workspaces/kprog-raw/aframe262/cut32-live.log
- cut64: driver 614210, child 614212; expected by 2026-12-06T23:34:15.106037+00:00; /workspaces/kprog-raw/aframe262/cut64-stages.json; /workspaces/kprog-raw/aframe262/cut64-frames.log; /workspaces/kprog-raw/aframe262/cut64-live.log

Blocker: smallest completed rounded chain 608 B exceeds the stock 512 B limit. Session ends with the two measured cuts running; no foreground work remains.
