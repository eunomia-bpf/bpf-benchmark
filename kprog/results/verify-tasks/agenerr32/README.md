# Arm64 independent shadow-tag writes

Tracee named requests post-BYpc61, post-JKA8lH, post-xKDiTz: 0/3 accepted before; 0/3 new acceptances recorded at this handoff, with candidate generation and first-load collection pending. Earlier refusals at 16,777,217 processed instructions stay with their retained objects.

The agenerr31 capture maps B6958-B6969 to P 0x2f6c, stp xzr,xzr,[sp,#80]. The differing values are the shadow-tag words reloaded from fp-224 and fp-216 into R2. Their captured scalar identities change while the handler clears the low nibble and writes tag 11. Those slots each contain one tag; all upper bits start zero and are preserved by tag updates and clearing-only invalidation.

The candidate writes an independent low slot directly as one whole-word tag. Packed slots keep the previous masked update. This follows design.md's compile-time simulator specialization into instruction handlers. P and the checker are unchanged. The C check exercises the actual tag-write macro over 365,968 updates, including all 16 tags, independent slots, packed slots, and packed-neighbor preservation.

Restored candidate chain: 8fdde73940, 827b44b9c5, dbef798666, a467bc8e5a, 729ec21cc6. The new candidate is fe185caade (production +3/-1, freeze evidence +1). These commits remain in the task worktree and have not landed.

Generation uses that worktree's gen.py for the three named requests, with three workers and the generation-only 6 GiB limit. The prepared driver compares each object with bsame.py, stops on same or a retained vindex claim, and reserves only a first changed-object load. Spark1 and Spark2 workers use separate 4 GiB KVM guests outside the generation limit. The collector verifies archive hashes and adds each actual verdict to vindex. Source and verification commits are in run.json.

Raw output and process records are under /workspaces/kprog-raw/agenerr32/. result.md gives the next step. No new ordinary verdict was available when this receipt was written.
