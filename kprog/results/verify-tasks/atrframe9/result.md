# arm64 Tracee copy extent stack-slot continuation

Named cohort post-r9Lp3W: before 0 accepted / 1 refused; after retained verdicts 0 accepted / 1 refused. Zero claims, zero guest loads and zero new checker verdicts. Whole-application counts remain with the coordinator census.

Candidate commits in task worktree /var/tmp/kprog-worktrees/kprog-atrframe9: 7aaca27b14 recomputes the requested extent from the caller limit, and 8b8645ad9e corrects its macro continuation. No production changes have landed. Base: 26d295af24. Production delta at the tip is +11/-9 across arm64_sim_local_bpf.h and VerifierLoopShaping.h; freeze evidence adds 2 lines; zero test-source lines.

The saved five-patch series could not apply to the current scalar-copy macro after 61ca555312 inlined its recovered reads. The candidate ports its encoding into the current implementation using the existing probe-load helper and leaves the new inline function available. The request still uses the original source program and static checker.

## Measured instruction evidence

On the retained atrframe7 B at 9900fbe257, helper B28 loads the requested limit from offset -40, B29 shifts it left 32, B30 stores that duplicate at offset -72, and B129 reads it for the return packing. That spill raised the helper depth to 72, rounded to 96. The candidate removes the high packed limit and reconstructs the completed count with the caller's existing __a64_copy_limit.

The caller's deepest slot is -472, initially written with zero at B3074. Its precise source identity remains to be mapped. Its old depth rounds to 480, giving the recorded 576-byte total with the old helper. slot-evidence.json and caller-lines.txt under the raw directory retain the instructions. Final generation now measures one emitted entry function with depth 472, rounded to 480, and no emitted helper frame. The current master already marks arm64_sim_bpf_probe_load_into always_inline; the port retains that qualifier. The measured 480-byte chain therefore includes current-master inlining as well as the extent change; it is not an isolated measurement of deleting the -72 slot.

The inverse relation completed = requested - remaining passed 25,171,968 combinations for requested 0..4095, completed 0..requested, and low byte 0/1/255; arithmetic.c and arithmetic.txt retain the check. The copied bytes, recovered-read outcomes and first-zero exit remain on their original paths. The first two generations stopped at the macro continuation error and produced no B; their error records remain under gen/ and gen-fixed/.

## Completed generation, running first load, and exact next step

Generation at 8b8645ad9e completed with exit status 0. Output: /workspaces/kprog-raw/atrframe9/gen-final/arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W/. inspect-final.py measured rounded chain 480, bsame reported different executable/BTF material against the retained atrframe1 B, and vindex lookup found no verdict. stack-final-record.json retains the complete comparison and frame result.

First-load parent PID 89403 runs /workspaces/kprog-raw/atrframe9/load-once.py, started 2026-12-05T18:24:59Z. vindex claim returned 1 for key 22b2bd5118ed74dc91975b066b75eb68dbde7cba465cd13e334fde5023cccca2. One arm64 TCG guest uses CPUs 8-11, 2 vCPUs and 4 GiB, outside the generation memory limit. Expected completion is about 18:35Z; this is an estimate. The driver automatically records the first accepted/refused result with vindex add, with no retry. Guest log: guest-final.log; driver log: load-once.log; state: load-record.json; output: verdicts-final/<request>.{json,log.gz}. Verification tools come from 8b8645ad9e, with verify_guest.py byte-equal to the shared file at launch and its SHA256 retained in load-record.json.

Next read load-record.json and load-once.log. If a verdict exists, ensure index_add_rc is 0; if add failed after a verdict, add that existing verdict without loading again. Start checker log reading with python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py LOG and report only its verdict, processed count and first refusing instruction.

If the request gains acceptance, land the existing worktree with bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land atrframe9 and commit the landed verdict receipt. If it remains refused, keep the indexed verdict with this B/source commit, map the first refusing instruction and continue its measured cause or save/drop the candidate. If the guest ends before writing a verdict, inspect guest-final.log and preserve the existing claim; no second load is authorized by a repeated claim.

The current boundary is the first changed-B guest load in progress. Worktree creation was about 18:12Z; land or save/drop before its three-hour TTL. Source and preflight are committed or on the PVC. The new chain is measured at 480 bytes. No checker acceptance is claimed.
