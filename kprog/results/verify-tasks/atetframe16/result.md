Step remains open: generation is running; the candidate is committed but unlanded.
Tetragon before 0/16 accepted, after 0/16 accepted. No new B verdicts, comparisons or loads yet.
Candidate d2afbddbfad405a3ccebd830cea657dd2b691cfc: Recompute arm64 release intervals at each byte and tag use; production +56/-22; freeze rows +1; production tests 0.
Completed: 24,641 compiled BPF predicate cases, 230,400 byte-condition equivalence cases; 590,986 fixed-point equations; 48 release definitions and 76 stable uses checked across both representatives.
Background generation shell PID 713549, gen.py PID 713551, start 2026-12-05T10:01:58Z, estimated finish 2026-12-05T10:10Z. Log /workspaces/kprog-raw/atetframe16/generate.log; completion generate.rc; output gen/*/gen.json and trusted_arm64.bpf.o. No pending load or claim.
Worktree /var/tmp/kprog-worktrees/kprog-atetframe16 remains committed at d2afbddbfad405a3ccebd830cea657dd2b691cfc; retain it until generation ends, land or drop before its 3-hour TTL.
Next exact step: inspect generate.rc and gen/*/gen.json, then run /workspaces/kprog-raw/atetframe16/analyze.py. Inspect frame.json. Changed B with frame <=512 gets vindex claim/load/add once using the aregen guest path. When named requests gain, wt.sh land atetframe16 and regenerate the other fourteen. If still above512, start from deepest accesses in frame.json and the production patch in this receipt.
Start files: arm64_sim_local_bpf.h ARM64_SIM_L_RELEASE_OVERLAPS and ARM64_SIM_L_STACK_RELEASE; raw analyze.py; lifetime-check.json; retained atetframe10/storage/gen objects and atetframe15/lifetime-summary.json.
Blocker: generation output is the next dependency. No new frame measurement or acceptance is claimed.
