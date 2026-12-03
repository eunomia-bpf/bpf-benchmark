# Continuation
The options-size fix is landed and pushed; see README.md and evidence/landed-commit.txt. The loop candidate has no acceptance gain and remains a saved patch, with all new verdicts committed in this receipt.

Exact next step: resume pass-4 native count and state shaping at post-LfbSoQ using evidence/origins13.txt, /workspaces/kprog-raw/xhelparg12/round6/verdicts/x86_kvm_corpus_20261201_143829_608812-post-LfbSoQ.log.gz and its B object. Start from kprog/verifier_shaping.py append_x86_scalar_copy and kprog/formal/c/VerifierLoopShaping.h. The last candidate exposes count <= bound and nonzero last byte reaches bound, but a nonempty bound's first-byte/count relation remains unavailable across the call. The next implementation must preserve exact reads, count, zero/fault exits and register effects. Preserve accepted post-q9evfW and the twelve accepted original Tracee requests.

For post-fg2gAp/post-vGBOlO, start from /workspaces/kprog-raw/xhelparg12/post-fg2gAp.P.txt P0x46eb-0x47d5: the original <=4094 guard, eight-byte loop P0x4752, and 4/2/1-byte tail. Preserve the original memory access widths. This form is not recognized by x86_scalar_copy_loops.

Other remaining requests: post-3EJcuD, post-dn41Tr, post-rgPk8n, post-2m5FnS, post-FThtYp and post-ByqAD8. The ByqAD8 scalar-lane patch f319d033bc remains saved by xrange12; it was not applied here. Its P0x130a/P0x131b evidence remains in kprog/results/verify-tasks/xrange12/evidence/.

Use the corrected binary named in README.md for future first-verdict requests, or rebuild the shared default from the landed source. Existing retained B are not reloaded to test that rebuild.

No task generation or load job remains running. There are no pending PIDs or expected finish times. Raw output remains /workspaces/kprog-raw/xhelparg12/. The worktree has been removed. The nine refused requests remain B-side work; no P-side refusal has been established.
