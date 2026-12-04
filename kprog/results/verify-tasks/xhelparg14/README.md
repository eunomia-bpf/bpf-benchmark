# Bounded copy-loop continuation

The shared default verify-b was rebuilt from the landed options-size fix, 508fd438b146880fc4b7de0b44b8087745cb7257. Both options-copy unit inputs passed without a kernel load. Its SHA-256 is `8451b86df974ec724cf3c7ebcf1d354b4b90aa89002c191351c9dfd218929a96`.

Round9 finished all 22 generations. Eleven new eligible B objects were each loaded once and accepted; nine exceeded the 512-byte stack limit in preflight, and post-2m5FnS/post-rgPk8n remain with copyhelper. All loads used recorded application map shapes, the worktree verification source at 508fd438b1, bsame comparisons and the shared verdict index. See evidence/round9 and runs/round9. The 800 actual-header copy cases passed for bounds, first zero, overlap and recovered faults.

The map-copy candidate is saved in evidence/round9/candidate.patch. No production change was committed or landed. The unmodified worktree base, fc1c506f7228f32c1619bd483994c2153c601a00, independently generated post-ByqAD8 B identical to the round10 accepted object: `275364f019c426d96cea166880801b391f37af5e4dc7a767384b6dd6e832cb5e`. Its native proof object is also identical. The index lookup retained the accepted verdict without another load. See evidence/baseline11/{comparison-round10.txt,P-comparison.txt,lookup.json,context.json}.

Post-ByqAD8 retained runs remain separate: round7 accepted at 1,641,210 processed instructions; round9 accepted at 1,576,749; round10 accepted at 4,071,798. Baseline11 reused round10 by equality. Round11 was generated for stack comparison and was not loaded: its three previously accepted requests still exceed 512 bytes.

These are the 22 named requests' retained receipt counts, not an application census. Tracee: 13/20 before, 14/20 after; Tetragon: 0/2 before and after. The original thirteen-request Tracee cohort remains 12/13 retained accepted. The three historical accepted requests post-GGEWu5, post-O6Ccyo and post-q5UtGl have fresh base frame sizes 608, 800 and 696 bytes. Their round10 B objects are identical to the unmodified base objects. Fresh-source coverage therefore still has those three stack blockers; retained acceptance is not a claim that these new oversized B objects were loaded. See evidence/baseline10/frame-origins.txt and mir-frames.json. Their first oversized compiler stack stores are B1/-592, B3/-536 and B9/-520 respectively; these are generated spills rather than instructions in P.

The change review compared the candidate against unchanged source and removed the production edit when unchanged source yielded the accepted request. The native proof comparisons stayed identical. Design basis: kprog/docs/design.md describes a faithful ISA interpreter specialized to the target program and the stock checker's ordinary abstract interpretation.

| Request | Application | Before retained | After retained | Round9 generated B |
|---|---|---|---|---|
| post-7t9BDI | tracee | accepted | accepted | accepted; see retained log |
| post-BmIydG | tracee | accepted | accepted | accepted; see retained log |
| post-GGEWu5 | tracee | accepted | accepted | preflight stack 608 bytes; no load |
| post-GJJQGA | tracee | accepted | accepted | accepted; see retained log |
| post-IJen2h | tracee | accepted | accepted | accepted; see retained log |
| post-LfbSoQ | tracee | refused | refused | preflight stack 520 bytes; no load |
| post-UL37I6 | tracee | accepted | accepted | accepted; see retained log |
| post-d0uhYQ | tracee | accepted | accepted | accepted; see retained log |
| post-gkyVsF | tracee | accepted | accepted | accepted; see retained log |
| post-lMhRCh | tracee | accepted | accepted | accepted; see retained log |
| post-q5UtGl | tracee | accepted | accepted | preflight stack 696 bytes; no load |
| post-tWMlC2 | tracee | accepted | accepted | accepted; see retained log |
| post-3EJcuD | tracee | refused | refused | preflight stack 656 bytes; no load |
| post-dn41Tr | tracee | refused | refused | preflight stack 568 bytes; no load |
| post-FThtYp | tracee | refused | refused | preflight stack 616 bytes; no load |
| post-2m5FnS | tracee | refused | refused | copyhelper; no round9 load |
| post-rgPk8n | tracee | refused | refused | copyhelper; no round9 load |
| post-fg2gAp | tetragon | refused | refused | preflight stack 560 bytes; no load |
| post-vGBOlO | tetragon | refused | refused | preflight stack 560 bytes; no load |
| post-O6Ccyo | tracee | accepted | accepted | preflight stack 792 bytes; no load |
| post-ByqAD8 | tracee | refused | accepted | accepted; see retained log |
| post-q9evfW | tracee | accepted | accepted | accepted; see retained log |

All retained logs and run numbers are in runs/ and evidence/all-vlog.tsv. Raw B objects and generation products retained on the PVC are under /workspaces/kprog-raw/xhelparg14/.
