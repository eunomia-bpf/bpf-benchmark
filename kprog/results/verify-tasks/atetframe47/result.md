Continuation receipt: interval trace and pending generation recorded; no production landing.

Candidate commits:
95b0655d97 Preserve scalar tag identity during arm64 frame investigation (unlanded).
04a9690c12 Preserve zero-extended copy identity in arm64 frame lowering (unlanded).
Receipt commit is reported in the final message.

Tetragon cohort: 0/16 -> 0/16 accepted; post-JJoagQ: 0/1 -> 0/1. No other applications processed. No new load or claim.

Measured cause: the native index bound is 0..4; offset 24224 plus the 4-byte element yields a maximum access end of 24244 within value size 25632. Candidate uses equivalent zero-extended MOV32 to retain the copy identity before the original comparison. Prior verdict remains refused at B490057, processed 1237, source 5b78aef7fa.

Running generation: driver PID 262631, gen.py PID 262634, trusted_service.py PID 262662. Expected completion 5–15 minutes after this receipt. Outputs /workspaces/kprog-raw/atetframe45/generation.log, generation.rc, candidate.rc, map-ext-measurements.json and JJoagQ.map-ext.bpf.o. Worktree /var/tmp/kprog-worktrees/kprog-atetframe45 remains for this running job; deadline 2026-12-06 00:29 UTC.

Exact next step: inspect candidate.rc, run raw prepare.py (bsame plus claim); only a different B with claim exit 1 gets package.py and one Spark load using raw load.py, then collect.py. For a gain, integrate external lifetime/provenance/mapping stages and compare integrated B with loaded B before committing and wt.sh land atetframe45. For a refusal, retain verdict/evidence and save/drop atetframe45. Existing atetframe43 result.md was already committed and matches. No external blocker. See kprog/results/verify-tasks/atetframe47/README.md for paths and load details.
