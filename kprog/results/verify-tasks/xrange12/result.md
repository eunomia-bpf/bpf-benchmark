# Continuation

Candidate commit: f319d033bc8438a77ae2b40c4f7c0117dbaf76fc (saved, not landed).
Saved source patch: /workspaces/kprog-raw/worktrees-saved/kprog-xrange12-20261203T193907Z/0001-Keep-scalar-stack-lane-calculations-inside-their-ori.patch
Raw output: /workspaces/kprog-raw/xrange12/
Verification-code commit: 2bd897813666ac8b475ef08c9d874681cc8c03e8

Next step: address post-ByqAD8's processing-state growth so the stock checker reaches and completes the original P0x130a/P0x131b copy path. Start with evidence/candidate-B158685.txt, evidence/candidate-state.txt and evidence/post-ByqAD8-P-helper-loop.txt: this run stops immediately after the P0x11b9 helper call, not at a pointer shift. The current-master run separately reaches the limit inside P0x131b's copy read; its state is evidence/baseline-state.txt. Inspect the existing ranges/loop/helper shaping at kprog/verifier_range_shaping.h, kprog/verifier_shaping.py and kprog/formal/c/VerifierLoopShaping.h against these exact P instructions. Recreate a task worktree with wt.sh and apply the saved patch if continuing scalar lanes. Preserve accepted post-q9evfW and load only changed B after canonical comparison.

Acceptance remains Tracee 1/15 and Tetragon 0/2 in the named cohort, with zero accepted losses. post-ByqAD8 has no P-side cause established and remains B-side work. The scalar-lane pointer path has static evidence but incomplete verifier traversal. No running PIDs or expected finish times remain.
