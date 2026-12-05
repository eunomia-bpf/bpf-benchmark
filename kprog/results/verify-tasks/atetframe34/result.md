# Exact continuation

Candidate commit: 6b94e26898, unlanded, in /var/tmp/kprog-worktrees/kprog-atetframe34 at base 8974ae7635. The worktree has no production edits after the commit. Do not drop it while its generation is running.

Background driver PID 134418 began 2026-12-05T19:18:49Z. Expected generation plus scalar spill measurement completion: approximately 19:30Z, an estimate from atetframe33. Descendant PIDs at checkpoint are in instruction-evidence.json. Logs are /workspaces/kprog-raw/atetframe34/generation.log; stage markers are source-check.rc (0), generation.rc, lifetimes-ext.rc, map-ext-measure.rc and candidate.rc. The session ends at the running-generation dependency boundary without waiting.

Start with candidate.rc and generation.log, then map-ext-measurements.json, chain-measurements.jsonl and BZEDvA.retained-comparison.txt / JJoagQ.retained-comparison.txt. Expected final objects are /workspaces/kprog-raw/atetframe34/BZEDvA.map-ext.bpf.o and JJoagQ.map-ext.bpf.o. The external frame scripts are prepare_ext.py, provenance.py and map_ext.py; packed/gen retains the generated objects and contexts, mir retains compressed before-prologepilog MIR. Their generation is pinned to the candidate commit.

If generation failed, read the short gen.json error and generation log and repair that failed stage only. The capture wrapper is capture-clang.py, invoked through CLANG; it runs the task worktree stock clang unchanged and copies before-prologepilog MIR to raw storage. Intermediate compiler files may be cleaned only after the measured step.

If the changed B fits the 512-byte rounded call-chain cap, resolve actual inner map shapes and context with this worktree kprog/verify, compare with the latest retained B through bsame.py and query vindex. Reuse a same B verdict. For a different B, claim, load once outside the generation memory limit on the existing arm64 guest path, and add its verdict. No claims were acquired and no new B was loaded in this session. The atetframe33 refused B must not be loaded again.

If the new B is refused, summarize only verdict, processed count and first instruction index, then trace that instruction. The measured source cause of the previous shift is resolved in generated source, but its replacement B has no checker verdict yet.

If the representatives gain, integrate any still-needed scalar spill experiment into frame_allocation, remove raw-script dependency from the production path, generate from the integrated source, compare and load only changed B, then wt.sh land atetframe34. Only after landing, generate and check the other fourteen still-refused requests. Keep existing verdicts at their B identities. Named acceptance remains 0/16, with no landed change at this checkpoint.
