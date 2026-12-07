vfhist10: prior verdict recorded; integer-constant candidate committed and running.

Commits:
59c67bfbd5 — Pack frame value webs and rematerialize equal global addresses (337 production additions, 3 freeze rows; continues 469c39d9d6 and 93ffc00abe); unlanded.
a576f90f5c — Rematerialize equal integer constants from private frame slots (3 production additions/2 deletions, 1 freeze row); unlanded.

Named Tracee post-x5cCW4: 0/1 -> 0/1 retained; candidate verdict pending.
Historical retained application counts: Tracee 75/95 -> 75/95, Tetragon 18/38 -> 18/38, OTel 6/6 -> 6/6, total 99/139 -> 99/139. No census run.
B at 93ffc00abe refused B370: eight-byte zero store at fp-520; processed 344; stack 504+0. Claim reserved (exit 1), add exit 0, one load. Generation and verification source 93ffc00abeaf58c2c8845660e12a21e30d9999b3. This session summarized its existing log with vlog.py and did not claim or load it again.
Prior main frame 520 B, helper frame 16 B. Packed extent 500 B rounded to 504 B; direct-web live peak 488 B. Two address-taken objects remain outside the packed area: 1 B at fp-505 and 8 B at fp-520. B370 initializes the latter before the lowering of P PC 0x1fb, mov ecx,DWORD PTR [rax]. See prior-instruction-source.json.

Candidate reconstructs exact MOV_ri and LD_imm64 integer constants at eight-byte direct reloads when all reaching stores have identical recipes. Volatile accesses, unequal or undefined reaching values, and register clobbers retain their existing handling. Twenty-two focused checks pass, including signed and wide constants and equal/unequal branch joins. Driver scripts compile.
Prior vfhist9 worktree saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-vfhist9-20261207T030055Z.

Active jobs:
PID 990350: frame measurement, /workspaces/kprog-raw/vfhist10/{diagnose.log,frames.json,webs.json,interference.json.gz}; expected about 03:07 UTC.
PID 991887: generation, comparison and single-load driver, /workspaces/kprog-raw/vfhist10/{generate.log,gen,candidate-comparisons.json,candidate-completion.json,candidate-vlog.txt,guest-001}; expected about 03:16 UTC.
Generation processes alone have a 6 GB limit; the guest load runs outside that limit. The driver compares the most recent retained B at 93ffc00abe using bsame.py, stops at same, and stops on claim exits 0 retained or 3 busy; exit 1 reserved permits one load, followed by add. Indexed inner-map shapes are reused from vfhist9/inner.
Candidate worktree: /var/tmp/kprog-worktrees/kprog-vfhist10 (created about 02:57 UTC; land/drop before 05:27 UTC). Scratch: /var/tmp/kprog-tmp/vfhist10/. Measurement still reads /var/tmp/kprog-tmp/vfhist8/baseline.mir; retain it until PID 990350 finishes.

Exact next step: after these jobs exit, read frames.json and candidate-completion.json once, summarize any guest log with coordinator/tools/vlog.py, and do not repeat generation, claim or load. If post-x5cCW4 gains, land with wt.sh land vfhist10 and record its verdict at the landed commit. Otherwise map the new first refusal to P, or compare remaining frame objects with the new live peak; record that evidence, then wt.sh drop vfhist10. Preserve all indexed verdicts. Commit the final receipt using csub/commit.sh. Remove compiler intermediates after their final use. This session ends under the no-wait rule; the pending measurement and verdict determine the next change.
