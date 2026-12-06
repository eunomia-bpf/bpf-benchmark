Candidate commit: e3faafa342 Rematerialize unchanged affine frame values during x86 generation (3 production lines; 1 freeze-opening line). Not landed.
Inherited candidates: 9aa3051144, 619c344f0e, 9ea054c13d, 3c562723b5, 789894aad7, c5911cbbf6; not landed.
Tracee post-LSEu4v: before 0 accepted / 1 refused; completed after 0 / 1. New candidate verdict pending.
Production B at 9aa3051144: same as retained xlsframe71 production B; no new load. Retained refusal B561274, 16,777,217 processed. Rounded chain 544 B.
Checks: four affine dataflow cases passed; 4096 native length cases passed; four-byte tail cursor maximum 4088.
Measured cause: production B/MIR lacks the diagnostic private scalar payload array; remaining diagnostic lifetime, payload, byte and discriminator layout is still outside production.
Cursor evidence: native cap at P0x155d/P0x1563/P0x156d; diagnostic cursor-array word 288 reload in bb.48304 before exit, low32 tail use in bb.48731; tail store P0x15ed, next instruction P0x15f1 OR 4.
Running PID 690497: generate-affine.sh -> gen-affine/, log generate-affine.log, marker generate-affine.exit. Expected completion about 2026-12-06 07:39 UTC. No load running.
Exact next step: inspect generation marker/gen.json; if generated, start affine_check.py once as documented in raw README (compare, claim, one reserved load, add), measure frame, summarize first refusal/processed count, lookup indexed verdict; land xlsframe72 on gain, otherwise record and drop it.
Worktree /var/tmp/kprog-worktrees/kprog-xlsframe72; created 07:21 UTC, TTL ends 10:21 UTC. Retain it for the running generation, then land or drop promptly.
Raw output /workspaces/kprog-raw/xlsframe72/. Receipt kprog/results/verify-tasks/xlsframe72/README.md.
