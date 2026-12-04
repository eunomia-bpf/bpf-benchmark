# x86 private-tag frame regression

The adjacent comparison identifies 8630a1ba4411dd849634d7c1273acc39a5e84c66, Retain private tag-word values through x86 specialization, as the frame-growth change. Its parent is a1bcdc1ce600187b8c2e209b738e623dadc8ff9d. It changes the private tag-word binding from volatile to nonvolatile. The four bisect points were generated without checker loads.

| Source point | post-GGEWu5 MIR frame | post-q5UtGl MIR frame |
|---|---:|---:|
| a1bcdc1ce6 | 512 | 456 |
| 8630a1ba44 | 600 | 704 |
| 18ef0371c3 | 752 | 768 |
| Task base 10be8c0309 | 600 | 720 |

The earlier xhelparg14 baseline10 run separately records 608 and 696 bytes. The original xhelparg11 B objects retain their accepted decisions, with checker stack depths 504 and 448. Each run retains its source and numbers.

## Candidate results

Production commits and landings: zero. The landing condition remains open. The worktree was dropped after saving its final source patch.

| Run | post-GGEWu5 | post-q5UtGl | post-rPCXXl | post-lWi6aF |
|---|---|---|---|---|
| explicit-tags | accepted, 12652639 processed, stack 504 | accepted, 1824607, stack 448 | accepted, 1136294, stack 384 | refused B1188887, 8905, stack 400 |
| master-tags | accepted, 11435551, stack 504 | accepted, 3762310, stack 456 | accepted, 1070807, stack 384 | refused B1188363, 8872, stack 392 |
| folded-tags | accepted, 11720253, stack 504 | accepted, 1901169, stack 456 | accepted, 1050246, stack 392 | refused B1161831, 8799, stack 400 |
| loop-tags | accepted, 11430014, stack 504 | accepted, 3869194, stack 448 | accepted, 1003583, stack 392 | refused B1053864, 8846, stack 400 |

Every post-lWi6aF refusal above is the checker's literal message: verifier bug: backtracking idx -1. The short refusing register/branch window was inspected for explicit-tags. The original xbig B retains acceptance. This session establishes no P-side failure for this request.

The selected Tracee cohort retains 4/4 accepted before and 4/4 after this unlanded work. Each candidate separately has 3/4 accepted. The target pair has two accepted candidate B objects; the compatibility pair has one accepted and one refused candidate B. BCC, Cilium, Katran, OTel and Tetragon have zero selected requests. Full application counts remain with the coordinator census.

Explicit-tags restores volatile tag-word storage. Master-tags includes concurrent zero-fill lowering. Folded-tags folds known tags and uses explicit reads for unresolved nibbles. Loop-tags instead materializes unresolved private tag words immediately before and after fused copies. Loop-tags produces target MIR frames 504 and 456; its other direct stack-access depths are 392 and 416. final-candidate.patch contains the last complete worktree diff, including inherited zero-fill source changes. Its own copy-loop hunk introduces tag_storage and its two expansions.

Design basis: specialize the faithful interpreter to P and compile B for the stock verifier. All four loop-tags native proof objects compare identical to folded-tags; folded-tags proof objects compare identical to the accepted original objects. The checker, loader and native P have zero changes. No timing run occurred.

## Evidence

There are 24 completed B generations and 16 distinct first loads across four candidates. Changed B were compared with bsame and queried in the shared verdict index before loading. Final lookups retain the three existing loop-tags acceptances and load only post-lWi6aF. Actual verdicts were added to the index. Each run retains comparisons, contexts, inner shapes, source patches, generation records, complete compressed checker logs and first-view vlog summaries.

Loads used verification source at 10be8c0309 and verify-b SHA-256 8451b86df974ec724cf3c7ebcf1d354b4b90aa89002c191351c9dfd218929a96. Batch records contain source/tree identities and before/after hashes. One guest launch inherited a 6 GB address-space limit and stopped before loading B; load-lWi6aF.log records the subsequent first load.

The folded getter's separate value check passed 8192 dynamic nibble cases and a constant tag; clang folds the constant case to a literal return. These checks belong to that candidate. merge-render.json records identical rendering for all four requests with newer master context/byte-range changes. The loop-tag rendering comparison also returned identical for all four.

A final generation-free preflight applies the existing master reuse_frame_storage function to retained base MIR. post-GGEWu5 shares zero slots and retains a 600-byte frame; post-q5UtGl shares one slot and has a 712-byte frame. No B load occurred for this preflight.

Raw outputs: /workspaces/kprog-raw/xregress3/. Worktree save: /workspaces/kprog-raw/worktrees-saved/kprog-xregress3-20261204T010610Z/. Generation and loads have completed; no pending PIDs remain.

## Exact next step

Continue the compiler storage repair from loop-tags/source.patch, loop-tags/frames.json, loop-tags/comparisons-final.json, loop-tags/vlog.tsv and B objects under /workspaces/kprog-raw/xregress3/loop-tags/gen/. The full worktree diff is final-candidate.patch. Start with kprog/verifier_shaping.py's fused-copy tag_storage hunk and frame allocation, and the private tag-word binding in kprog/x86/x86_sim_inline.h. Preserve constant tag facts, target frames within 512 bytes and both xbig acceptances. The blocker is post-lWi6aF's recorded precision-backtracking refusal. Generate the four named requests, compare B, retain indexed decisions, load each new B once, and land after all four keep acceptance.
