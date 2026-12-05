# xlimit40 continuation

Candidate: 0c70977698, not landed. Tracee named cohort 0 accepted / 1 refused before and after the current retained-verdict snapshot; candidate refused, phase complete at 2026-12-05T16:16:59.367283+00:00. Other applications: zero generation / zero loads.

Background driver PID 1053102; generation subshell PID 1053104 (snapshot before receipt). Expected finish about 2026-12-05T16:16:36Z, estimated from xlimit38's 122-second generation/load sequence, not a deadline. Logs and durable outputs: /workspaces/kprog-raw/xlimit40/start.utc, generate.log, generate.exit, candidate-state.json, frame-evidence.json, candidate-guest.log, candidate-verdicts/, exit and end.utc. No job was stopped. Worktree /var/tmp/kprog-worktrees/kprog-xlimit40 remains for the driver and landing; its source commit is 0c70977698. Do not drop it while the driver uses it.

Exact next step: inspect candidate-state.json and exit. For a new refusal, summarize candidate-verdicts/*log.gz with coordinator/tools/vlog.py and preserve the verdict next to candidate 0c70977698; drop the worktree with wt.sh drop xlimit40 after preserving all evidence. For acceptance (including indexed reuse), land with wt.sh land xlimit40 and commit a receipt update. Do not regenerate or reload an already indexed B. If phase=error, repair the recorded driver error and resume only its unfinished step; never replay a completed claim/load. The frame analysis must report rounded_chain <= 512 before loading.

Start files: /workspaces/kprog-raw/xlimit40/pipeline.py, run.sh, candidate-state.json, cause.md; candidate kprog/x86/verifier_shaping.h and kprog/verifier_shaping.py. Retained comparison B: /workspaces/kprog-raw/xlimit38/gen/x86_kvm_corpus_20261201_143829_608812-post-g3rXmG/trusted_x86.bpf.o. Request context: /workspaces/kprog-raw/xcensus22/contexts/x86_kvm_corpus_20261201_143829_608812-post-g3rXmG.json.

The measured cause and source-equivalent candidate are recorded. Remaining dependency: the candidate generation/comparison/first-load result, followed by landing if the named request gains.
