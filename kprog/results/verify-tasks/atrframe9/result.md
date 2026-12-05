# arm64 Tracee copy extent stack-slot continuation

Named cohort post-r9Lp3W: before 0 accepted / 1 refused; after retained verdicts 0 accepted / 1 refused. Zero claims, zero guest loads and zero new checker verdicts. Whole-application counts remain with the coordinator census.

Candidate commits in task worktree /var/tmp/kprog-worktrees/kprog-atrframe9: 7aaca27b14 recomputes the requested extent from the caller limit, and 8b8645ad9e corrects its macro continuation. No production changes have landed. Base: 26d295af24. Production delta at the tip is +11/-9 across arm64_sim_local_bpf.h and VerifierLoopShaping.h; freeze evidence adds 2 lines; zero test-source lines.

The saved five-patch series could not apply to the current scalar-copy macro after 61ca555312 inlined its recovered reads. The candidate ports its encoding into the current implementation using the existing probe-load helper and leaves the new inline function available. The request still uses the original source program and static checker.

## Measured instruction evidence

On the retained atrframe7 B at 9900fbe257, helper B28 loads the requested limit from offset -40, B29 shifts it left 32, B30 stores that duplicate at offset -72, and B129 reads it for the return packing. That spill raised the helper depth to 72, rounded to 96. The candidate removes the high packed limit and reconstructs the completed count with the caller's existing __a64_copy_limit.

The caller's deepest slot is -472, initially written with zero at B3074. Its precise source identity remains to be mapped. Its old depth rounds to 480, giving the recorded 576-byte total with the old helper. slot-evidence.json and caller-lines.txt under the raw directory retain the instructions. A smaller new frame is not yet measured.

The inverse relation completed = requested - remaining passed 25,171,968 combinations for requested 0..4095, completed 0..requested, and low byte 0/1/255; arithmetic.c and arithmetic.txt retain the check. The copied bytes, recovered-read outcomes and first-zero exit remain on their original paths. The first two generations stopped at the macro continuation error and produced no B; their error records remain under gen/ and gen-fixed/.

## Running generation and exact next step

Final parent PID 84302 runs /workspaces/kprog-raw/atrframe9/generate-final.sh, launched about 2026-12-05T18:19:46Z. Estimated finish is 18:30Z; this is an estimate. The only generation worker uses CPUs 8-19 and a 6 GiB generation-only limit. Output: gen-final/arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W/. Log: generate-final.log; exit receipt: generate-final.rc. No guest has started.

When generate-final.rc exists, run python3 /workspaces/kprog-raw/atrframe9/inspect-final.py. It checks gen.json, measures frames, compares the new B with the retained atrframe1 B via bsame.py, prepares context-final.json and performs vindex lookup without claiming or loading. If generation failed, start from gen-final/.../generation.log.

If the rounded chain remains above 512, map the new deepest caller/helper slots and reduce the measured live range in kprog/arm64/arm64_sim_local_bpf.h and kprog/formal/c/VerifierLoopShaping.h, then generate the next changed B. If it fits and bsame says different, use vindex claim and honor every return code; only a new reservation permits its first standard load. Adapt atrframe7/prepare.py and load.py for atrframe9/gen-final and the fresh phase; use Windows OpenSSH to Spark, or the documented arm64 guest path, outside the generation memory limit. Add the actual verdict immediately. Same B keeps its existing verdict with zero load. Land with wt.sh land atrframe9 only on the named request's gain; otherwise preserve its verdict and save/drop the candidate with the exact next instruction.

The current boundary is final generation in progress. Worktree creation was about 18:12Z; land or save/drop before its three-hour TTL. Source and preflight are committed or on the PVC. No checker acceptance or frame reduction is claimed.
