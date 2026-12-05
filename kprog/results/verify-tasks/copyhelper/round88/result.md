Copy/fill candidate verdict and frame evidence, round 88

Step complete. Both named requests generated from clean, stable source 64977c9e3f66c6b90c81c55c8a7b103e0c2b6fff. Their source identities match before and after generation. The verification source is the same candidate commit; verdicts.json records its kprog/verify tree identity. Both bsame comparisons against the retained round81 objects returned different. This session generated and loaded no additional B.

post-fg2gAp received one reserved first load in round87: refused, processed=212,173, first refusal B128618, an eight-byte R8 store at fp-528. The source mapping is P0x1330; packed MIR block 21525 contains STD killed $r8, %stack.344, 0. post-vGBOlO stopped at retained-index with the same indexed B/context verdict from post-fg2gAp, so it received zero loads. The shared index records exactly one matching load. Both requests therefore have a recorded refusal for B at 64977c9e3f. completion.json, verdicts.json, vlog.tsv and the compressed load log retain the decisions and evidence.

The final candidate frame is 528 bytes for both requests, with 66 eight-byte packed cells. The reuse analysis, after separating block-local lifetimes, records a maximum of 65 simultaneously live eligible cells. The earlier count-reload diagnostic at 026da243cc measured 544 bytes, 68 packed cells and 67 simultaneously live eligible cells. Its measurement remains in round87. The final candidate reduces that diagnostic frame by 16 bytes and remains 16 bytes above the checker's 512-byte frame bound. The original 528-byte candidate at 8dd8b1637b remains recorded as refused at B128614 after 212,174 processed instructions; the retained 504-byte B at 225c923d062e remains recorded as refused at B572970 after 16,777,217.

At P0x1330 the final candidate has stack writes at fp-392, fp-504 and fp-528, a read at fp-512, and a four-byte write at fp-24. The earlier 528-byte candidate has those same stack offsets; its first refusal instruction was B128614. The retained 504-byte B has no accesses at fp-512 or deeper. The final candidate has 121 accesses at fp-512 or deeper, compared with 117 in the earlier 528-byte candidate. The qword-site reads remain at fp-448, fp-448 and fp-456 for P0x43a9, P0x458b and P0x4752 respectively, matching the earlier 528-byte candidate; the retained 504-byte B reads fp-432, fp-432 and fp-440 at these sites.

The current lifetime analysis records live-out maxima of 63 near P0x1330 and 64, 65 and 65 near the three qword sites. Cell identifier %stack.344 occurs in the live sets near P0x1330 and the latter two qword sites. frame-lifetimes.json records the exact blocks, successor edges, eligible live sets and stack accesses. before-mir-lifetimes.json preserves the corresponding prepacking neighborhoods, and spill-sites.json compares the retained B, earlier candidate and final candidate. The diagnostic's returned transformations were not applied.

Inherited accepted/total counts, without a new census:

| Application/cohort | Before | After |
| --- | --- | --- |
| Named x86 Tetragon | 0/2 | 0/2 |
| copy/fill cohort | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

No production change landed because the named requests gained zero acceptances. wt.sh drop copyhelper87 saved all eleven candidate commits and the empty uncommitted diff under /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper87-20261205T225642Z, then removed the worktree. candidate-commits.txt retains the full chain, including 026da243cc (Reload invariant copy count after iterator calls) and 64977c9e3f (Reconstruct copy comparison from decoded exit induction). The bounded lifetime diagnostic finished; no task background job remains. The 70 compiler intermediate files under /var/tmp/kprog-tmp/copyhelper87 were removed after extracting evidence; cleanup.json and kprog/docs/cleanup-log.md record the removal. Raw objects, identities, indexed verdicts, logs and measurements remain on persistent storage.

Exact next step: restore the saved candidate chain ending at 64977c9e3f in a fresh authorized task worktree. Trace the definitions and uses behind the recorded R8 spill at P0x1330 (%stack.344, fp-528), and compare them with the live sets at the latter two qword sites; reduce the live storage required by faithful lowering while preserving the decoded exit-register and comparison behavior. Preserve the 4,088-case semantic evidence from round87. Generate only post-fg2gAp and post-vGBOlO, compare each new B with its latest retained B, reuse same/indexed verdicts and load only newly reserved changed B once. Land only if the named requests gain; otherwise record the next measured cause and save/drop.

Blocker: the current candidate requires a 528-byte frame and is refused on the ordinary 512-byte stack-frame invariant. No external dependency or running job remains.
