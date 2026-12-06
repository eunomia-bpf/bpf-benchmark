Production candidate (unlanded): c52bd2a375 Preserve proved arm64 context tags through scalar spills.
Restores the chain ending 8ccf488284 and applies the lookup-tag approach from f080b97745.
31 focused tests pass. Native P0x444 has x0=context and x2=3; generated source retains the ABI tag immediately before the existing tail-call operation.
Counts on landed source: Tetragon named scope post-BZEDvA 0/1 -> 0/1; candidate verdict pending. BCC/Cilium/Katran/OTel/Tracee: zero named requests each. Other fifteen retain prior verdicts.
Generation PID 562169 and first-verdict pipeline PID 562939 run detached. Expected generation completion about 05:53Z, then Spark1 16 GiB load. Raw output /workspaces/kprog-raw/atetframe110; pipeline-state.json tracks the phase.
Exact next step: when pipeline.done exists, inspect emitted-frame.json, comparison.txt, claim.rc, load-results.json and vlog.txt. Accepted: wt.sh land atetframe110, then remaining fifteen. Refused: map the new first instruction to source, commit that verdict/evidence and wt.sh drop atetframe110. Error: fix only its failed step, preserving existing claim.
Worktree /var/tmp/kprog-worktrees/kprog-atetframe110 created around 05:39Z; land/drop before 08:39Z. No external blocker. Session stops because only detached generation/verification remains.
