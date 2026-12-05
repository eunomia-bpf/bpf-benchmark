# Captured pointer/tag reconstruction

The two named cells were traced through the retained xframe57 machine input. Tracee slot 494 has 66 stores and 386 reads; Tetragon slot 277 has 69 stores and 100 reads. stores.tsv records each captured base, offset, definition location and tag expression. Each row in reads.tsv identifies its reaching stores and the read's tag predicate. Full symbolic dependency graphs remain in /workspaces/kprog-raw/xframe58/post-*-slot.json (or the same paths with .gz).

Tag constants were established at 11 Tracee store sites and 16 Tetragon store sites. Symbolic tag expressions retain conservative compatible nibbles; Tetragon's null capture at site 48 carries an incoming SSA tag that was not resolved to a local field update. This is an explicit remaining pairing dependency. Initial pointer contents stay unconstrained in this replay and are read only under the recorded tag predicate.

One-cell SSA reconstruction was implemented for both pilots; the table records compilation completion. It removes the selected private pointer's volatile accesses, promotes its captured values through ordinary SSA joins and preserves the existing tag computation. The address-use check found only direct accesses and lifetime intrinsics. Tracee also received a separate scalar-replacement experiment for the private tag storage. These are compiler-suffix experiments, not fresh gen.py production candidates.

| Experiment | Replay frame before B | Frame after B | Rounded chain B | Compile seconds |
| --- | --- | --- | --- | --- |
| post-MtIuQx | 640 | 640 | 640 | 65.87 |
| post-6yvtCV | 1016 | pending | pending | pending |
| post-MtIuQx-pair | 640 | 640 | 640 | 81.73 |

Tracee's two completed experiments retain a 640 B frame. Neither was kept. No production paths changed, no freeze rows were needed, and no production commit was landed. Each completed changed object was compared with its xframe57 replay object using bsame.py; measurements.json preserves the result. No stock-checker claim, load, or new verdict was issued, because no completed candidate's rounded chain fits 512 B.

| Application / named pilot | Accepted before | Accepted after |
| --- | --- | --- |
| Tracee / post-MtIuQx | 0/1 | 0/1 |
| Tetragon / post-6yvtCV | 0/1 | 0/1 |

These are named-pilot counts. Full-application counts and the 19-Tracee/33-Tetragon cohort were not refreshed. Retained xframe52 objects keep their recorded frames of Tracee 640 B and Tetragon 728 B (rounded 736 B), independently of the newer 1016 B Tetragon replay.

The task worktree starts at 954e7af1ce. The replay input was generated at 5a596aad97; packet_bounds_ir.cpp, verifier_range_shaping.h and verifier_shaping.py match that source byte-for-byte. Objects and logs are on the PVC under /workspaces/kprog-raw/xframe58; intermediates are under /var/tmp/kprog-tmp/xframe58. Generation processes alone use the 6 GB limit and CPUs 8-10. No timing or performance work ran.

Tetragon reconstruction is still compiling. Launcher PID 903093, Python PID 903095; inspect their current descendants before acting. Its expected finish is approximately 2026-12-05T13:50Z. Expected files: post-6yvtCV/measurement.json, post-6yvtCV/compile.log and post-6yvtCV.log under the raw directory. The unchanged task worktree remains at /var/tmp/kprog-worktrees/kprog-xframe58 because the pending compiler suffix uses its verifier_shaping.py; preserve it until that step finishes (created about 13:25Z, three-hour TTL).

Exact next step: read that measurement once it exists, verify the selected cell and tag SSA counts, and compare the new frame and bsame result. Keep a reconstruction only if the peak decreases; a complete chain at or below 512 B then requires fresh generation through this worktree's gen.py and the prescribed first claim/load/add. If its frame does not decrease, save/drop xframe58 after preserving the receipt, then derive path-correlated pointer/tag PHI recipes from stores.tsv, reads.tsv and the full slot graphs, starting with Tracee read line 1328 (tag 10, reaching site 0 tagged 9) and Tetragon site 48 (line 644704, incoming tag SSA). Prove the tag/definition relation across intervening field updates before replacing any read. The completed Tracee scalar-replacement variant supplies no frame reduction.
