# Tracee arm64 copy extent representation candidate

Tracee named cohort: post-r9Lp3W, before 0 accepted / 1 refused; after retained verdicts 0 accepted / 1 refused. This session adds zero checker verdicts. Whole-application counts belong to the coordinator census. post-LZV15h remains outside this step, with its recorded open cross-map string invariant.

Candidate commits: d3c5ec38ef carries the requested extent as an unconsumed extent across the existing helper; df1c449c6d decodes it inside the scalar caller so readonly-copy handling retains its existing encoding; 2ceb056dd6 limits freeze evidence to changed implementation paths. Production delta at the candidate tip is +7/-1 across arm64_sim_local_bpf.h and VerifierLoopShaping.h; freeze evidence is +2; zero test-source lines. The architectural lowering file is unchanged. No candidate has landed.

The design sentence is the equivalence of the faithful interpreter I and target ISA semantics. For the existing helper contract, 0 <= completed <= requested <= 4095, the helper encodes requested - completed, and its caller reconstructs completed before the existing register writes and count mask. All 8,390,656 legal requested-length/count pairs passed the arithmetic reconstruction check. Modes without bit 4 keep their return encoding. The readonly-copy route keeps its original representation. Byte reads, fault choices, stores, native exits and downstream flag writes remain on their existing paths. This checks count arithmetic; checker convergence remains unmeasured for this candidate.

The measured starting evidence is atrframe5 B16278's 75 interval representations and native P0x4270/P0x4274 checking remaining budget against requested length before P0x444c subtracts the returned count. Existing master already includes packed arm64 tags; no old packing patch was restored.

## Running generation

Parent PID 46682, /workspaces/kprog-raw/atrframe6/generate-final.sh, started 2026-12-05T17:39:31Z. One generation worker on CPUs 8-19, with the 6 GiB limit scoped to generation. Estimated finish around 2026-12-05T17:50Z; this is an estimate, not an observed completion. Output: /workspaces/kprog-raw/atrframe6/gen-final/arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W/. Logs: generate-final.log; exit receipt: generate-final.rc. It started at df1c449c6d; tip 2ceb056dd6 changes only the freeze evidence row. First candidate generation PID 45458 was stopped before loading after moving inverse decoding into the scalar caller; /workspaces/kprog-raw/atrframe6/gen is not the final candidate output. No guest, load, or index claim was started.

## Exact next step

Continue the live worktree /var/tmp/kprog-worktrees/kprog-atrframe6 before its three-hour TTL. Read generate-final.rc and the request's gen.json; generation errors start from generate-final.log. Compare its trusted_arm64.bpf.o with /workspaces/kprog-raw/atrframe1/gen/arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W/trusted_arm64.bpf.o using coordinator/tools/bsame.py. Same B retains its recorded verdict and receives no load. Recheck the shared verdict index for a retained acceptance before proceeding.

For a different B, use request_context with requests.tsv, new artifacts.json, the standard verify-b binary hash and previous-context.json's globals/inner_shapes; both previous-context.json and previous-index.json are in the raw directory. Run vindex claim and honor exits 0/1/2/3. Only exit 1 permits the first load; use the arm64 guest path from aregen/driver.py and atrframe1/load.py, outside the generation memory limit, with a fresh run directory. Add the verdict/log to vindex immediately. Start log reading with vlog.py and print only the verdict, processed count and first refusing index. If the named request gains, land atrframe6 with wt.sh; otherwise retain the verdict, save/drop the candidate and record the next measured instruction. Do not claim that this representation has reduced W22 states until that is measured.

Current boundary: final generation is running, so only waiting remains. The candidate is implemented and arithmetic-checked; comparison, first changed-B load and landing remain pending. No acceptance gain is claimed.
