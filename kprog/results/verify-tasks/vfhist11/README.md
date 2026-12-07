vfhist11: prior refusal mapped; tail-padding candidate committed and running.

Commit 96dc97bca4 — Place disjoint helper cells in packed frame tail padding.
Production: 380 added lines across frame_webs.py and verifier_shaping.py, including the unlanded predecessor changes; five freeze-opening evidence rows. Candidate unlanded.

Named Tracee post-x5cCW4: 0/1 -> 0/1 retained; candidate verdict pending.
Historical retained counts: Tracee 75/95 -> 75/95; Tetragon 18/38 -> 18/38; OTel 6/6 -> 6/6; total 99/139 -> 99/139. No census run.
B at a576f90f5c refused B368: eight-byte immediate zero store at fp-520, processed 342, reported stack 504+0. Its prior claim exit 1 reserved, add exit 0, and single load are preserved. This session only summarized its existing log with vlog.py.
Source mapping: generated source line 689, P PC 0x1fb, mov ecx,DWORD PTR [rax]. The write initializes the address-taken helper cell for that lowering.
Measured prior frames: 520 B main, 16 B helper. Direct-web live peak 488 B, packed extent 500 B, allocation 504 B. Remaining objects: one byte at fp-505, eight bytes at fp-520.
Candidate puts the one-byte object at aggregate offset 500 in unused padding. Every direct access and frame-address materialization uses the same coordinate change. Objects remain disjoint; fixed object sizes, volatile operations and P semantics are preserved. Forms outside the handled set retain their original object.
Expected main frame 512 B is a layout calculation; candidate measurement is pending.
Twenty-seven focused checks pass: 22 retained value-web/rematerialization checks and five tail-padding cases, covering coordinate consistency, non-overlap, alignment, references outside the handled set, access width, volatile operations, and debug locations.
Design sentence: kprog/docs/design.md requires a faithful 1:1 translation with no inserted checks. The change only relocates disjoint storage and preserves observable operations.
Previous vfhist10 worktree saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-vfhist10-20261207T031609Z.

Active jobs:
PID 1009353: frame measurement, /workspaces/kprog-raw/vfhist11/{diagnose.log,frames.json,webs.json}; expected about 03:21 UTC.
PID 1009352: generation, bsame comparison and single-load driver, /workspaces/kprog-raw/vfhist11/{generate.log,gen,candidate-comparisons.json,candidate-completion.json,candidate-vlog.txt,guest-001}; expected about 03:28 UTC.
Generation and measurement alone have a 6 GB limit; guest loading runs outside it. Comparison uses B at a576f90f5c. A same comparison stops before loading; claim exit 0 retained or 3 busy stops; exit 1 reserved permits one load followed by add.
Worktree /var/tmp/kprog-worktrees/kprog-vfhist11, created about 03:11 UTC; land/drop before 05:41 UTC. Scratch /var/tmp/kprog-tmp/vfhist11. Measurement reads /var/tmp/kprog-tmp/vfhist8/baseline.mir; retain until PID 1009353 finishes.

Exact next step: after both jobs exit, read frames.json and candidate-completion.json once and summarize any guest log with vlog.py. Do not repeat generation, claim, or load. On acceptance, wt.sh land vfhist11 and record verdict at the landed commit. On refusal, map its first instruction to P and record the remaining frame/call-chain or typing cause, then wt.sh drop vfhist11. Preserve indexed verdicts and raw logs. Commit the updated receipt with csub/commit.sh and remove compiler intermediates after final use. If reboot removes the worktree, restore candidate 96dc97bca4 into a fresh wt.sh worktree and finish only missing steps.
This session ends under the no-wait rule with the candidate generation and frame measurement running.
