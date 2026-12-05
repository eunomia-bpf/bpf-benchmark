# Copy function cohort completion

Candidate 8c1bb6e5d2, with freeze exception a6747b1e9d, has complete cohort verdicts and is ready to land with wt.sh land copyhelper44. Production delta: 3 additions, 1 deletion in VerifierLoopShaping.h. The existing current-date freeze row opens that header for this faithful interpreter representation change.

Named arm64 requests: post-nlZ2UW, post-T5EMM4, post-3mXO9a accepted; post-7iw23e, post-t69qvy, post-rLjXt6, post-fSeJSO, post-pzCbRM refused. The two Tetragon requests share one indexed B/context key; post-pzCbRM reuses post-fSeJSO's refusal after that first load. Named x86 requests post-3EJcuD, post-fg2gAp, post-vGBOlO reuse retained refusals. The first two are bsame-identical; post-vGBOlO has an indexed verdict. No x86 load was started.

Three newly claimed B were first-loaded in Spark1 KVM phase candidate44c, in fresh verdicts-arm64b output. Phase candidate44b exited before any program load because its output directory already existed; its archive and guest log are preserved. candidate44c completed with exit status 0, and each verdict was added to vindex under its original claim. verify tool commit c65d03ba6587a59916d4e33853e8757c12664b10. Comparisons and complete generation records remain in /workspaces/kprog-raw/copyhelper44; transport/collector scripts and logs in /workspaces/kprog-raw/copyhelper45. All generation and collection jobs have finished.

Before landing: cohort 29/43. On candidate landing: cohort 32/43; arm64 Tracee 22->25/31, arm64 Tetragon 0->0/2, x86 Tracee 7->7/8, x86 Tetragon 0->0/2. Earlier acceptances retain their own source and verdict.

Exact next step: land copyhelper44, then repair unused copy-function metadata for post-7iw23e. Its ELF .text contains arm64_sim_bpf_copy_scalar8 (69 instructions), while no relocation references that function. By contrast post-nlZ2UW has 24 references. The retained refusal is function-info/subprogram count mismatch before instruction processing. Start from kprog/formal/c/VerifierLoopShaping.h and arm64 frontend function linkage/dead-function handling; preserve called function behavior and the source program's byte reads. Generate only post-7iw23e, compare with bsame.py, then claim and first-load only a changed unindexed B. Accepted requests need no regeneration.

Blockers: none for landing. Function metadata follow-up remains.
