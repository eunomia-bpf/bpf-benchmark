# Tracee candidate instruction mapping

Request post-xKDiTz, entry trace_ret_vfs_writev_tail. Candidate and verification source: 2d172060eccb4af374319e9dd3e4f1ee3e17cb76, “Preserve joined arm64 equality comparisons across register moves.” Predecessor receipts: 34f3029d53 and fe75731d5b. The predecessor finalizer completed and saved/dropped the candidate at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr87-20261206T024133Z. The candidate is outside origin/master's recorded ancestry.

The retained indexed verdict is refused: 16,777,217 processed instructions, 288-byte frame, first refusal instruction B23631. Its canonical key is 072d6dddc449396e0b4fb402ead0983b071c86cd91a741274069bb0b7fe87eca. The read-only index lookup reports one matching load. Its checker log remains at /workspaces/kprog-raw/agenerr87/results/agenerr87-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz. The predecessor bsame comparison was different. This step generated zero B, made zero claims, and performed zero loads.

B23631 (byte offset 0x2e278) stores zero from r2 into frame offset -224 in LBB_END0_5996. DWARF assigns that compiler spill line 0. The preceding mapped instruction is B23623 at generated C line 53556, P+0x43d8: add x8, x9, #16. The following branch B23633 implements P+0x43dc: tbz x8, #63, P+0x43e8. Generated C line 53580 maps to P+0x43e0: ldr x9, [x8]. These P offsets refer to the retained linked proof object's trace_ret_vfs_writev_tail, rather than section offsets in the original multi-function request object.

The instruction window records where processing stopped. The checker reports the processing limit; it does not report a stack access error at this spill. The window alone does not identify the instruction responsible for most recurrent states.

Source mapping was reconstructed without compilation from the retained proof object and immutable request, using the candidate's four restored production files in a short-lived task worktree. The native input digest matches the predecessor artifact: d38c25de9007bae473811108e4ee6426164fa4bf251d34d1b01827925850ff0f. The candidate emitter and specializer already matched the task base. File digests, DWARF lookup, source lines, and both instruction windows accompany this receipt. The diagnostic restoration was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr88-20261206T024642Z; production files were not landed.

Tracee named cohort: 2/3 before and 2/3 after. Named request post-xKDiTz: 0/1 before and 0/1 after. Retained post-BYpc61 and post-JKA8lH keep their acceptances.

Next step: use the permitted single arm64 full-state diagnostic for B at 2d172060ec, adapting agenerr21/diagnose.py and analyze.py to this request's retained object, real inner-map shapes, and fresh output directory. Keep the existing indexed verdict, histogram visited B instructions, map the leading recurrent site to P, and select the next semantics-preserving lowering change from that measurement. A future changed B gets bsame comparison and one first load through the shared index.

Blockers: none. Background jobs started by this task: none.
