# Tracepoint context-load candidate

Source: e85be018dd60610869d93aeb6c62ab66363dc835, with candidate.patch (2 production lines added, 1 removed). Verification utility: c6db3ef927932077af2c9cbe7b9507c483d222f9. Raw output: /workspaces/kprog-raw/xctx4/. One newly generated B, zero guest loads. No production change landed.

| Application | Named accepted before | Named accepted after | Retained application census before | Retained application census after |
|---|---:|---:|---:|---:|
| bcc | 0/1 | 0/1 | 24/25 | 24/25 |
| tracee | 0/13 | 0/13 | 39/165 | 39/165 |

The retained full census is 183/385. This step produces no new application or full census. The 13 Tracee requests retain their prior verdicts and await the next step.

The candidate extends memory_access_typing::canonical_context_loads from kprobe to tracepoint sections. It follows design.md's sentence that a faithful interpreter is specialized for a particular target program and submitted to the stock verifier's ordinary analysis. P+0xa1/P+0xa4's signed-address branch stays present.

For post-AgV8jz the canonical B comparison reports same, hash 99e7176fb77ee33e9aefd4762a46869079c7c02c94615623becc197f89ec9382. The retained refusal is B120, dereference of modified ctx ptr R2 off=30 disallowed, processed=111, stack=200. The retained instruction is P+0xaa, movzwl (%rax), %eax. vlog-summary.tsv records the initial summary; equivalence.txt records the comparison. The unchanged B keeps its prior verdict without a load.

The frontend diagnosis confirms the tracepoint section is selected but the candidate pass reports constant context loads canonicalized=0. The load address is inttoptr(add(ptrtoint(entry ctx),30)). GetPointerBaseWithConstantOffset does not recover the entry context through that integer expression. The fallback asks guarded_context_tag for a tag equality in the predecessor; this predecessor contains P's signed-address comparison rather than a tag equality, so the fallback receives no tag. post-AgV8jz-evidence.txt records the instruction chain and pass output. No P-side cause is established by this step.

The candidate is saved and the task worktree is dropped because it gains no named acceptance. The next candidate needs to resolve direct context provenance through width-preserving casts and constant integer addition without requiring a tag guard when the expression itself proves the origin; the existing tagged_context_offset routine already traverses those forms. Preserve the signed-address branch and require matching context displacement on every participating PHI edge.
