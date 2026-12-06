# Immutable table-load candidate verdicts

The aframe253 pipeline completed with seven refusals for B generated at d7844ef4468f18f074776998da6181850ad20e7b; this is also the verification-source commit. Six changed B received their first load in the 16 GiB Spark guest path. post-XNsb6b reuses post-NgKbN3's indexed equivalent-B refusal. Each candidate differs from its predecessor under bsame.py. All seven read-only index lookups return the retained refusal. This collection performs zero generation, claim, or load calls.

| Request suffix | Verdict | First B instruction | Native P | Processed instructions | Stack bytes |
| --- | --- | --- | --- | --- | --- |
| 5BycZy | refused | B14771 | 0x1f80 | 7647 | 384 |
| 7Qnv2s | refused | B14771 | 0x1f80 | 7647 | 384 |
| Fa3tiZ | refused | B14771 | 0x1f80 | 7647 | 384 |
| NgKbN3 | refused | B14771 | 0x1f80 | 7647 | 384 |
| XNsb6b | refused | B14771 | 0x1f80 | 7647 | 384 |
| hy9rXv | refused | B14771 | 0x1f80 | 7647 | 384 |
| zxouP5 | refused | B15129 | 0x1e44 | 7743 | 360 |

The six-request group reads 8 bytes at task_info_map offset 200, from base offset 152 plus copy offset 48; the value size is 200 bytes. The seventh request has the same access shape. All seven BTF source anchors match their rendered native-load statements. instruction-evidence.json records each B path, SHA-256, source commit, indexed verdict key, retained log, predecessor comparison, and instruction context. collected-vlog.txt summarizes the checker logs; index-lookups.json preserves the read-only index observations.

The immutable-load candidate advances the first refusal from the earlier byte-copy sites (B9686/P0x1fcc for six requests, B15102/P0x1e90 for one) to the native 64-bit copy loads above. The measured group is a copy extent beyond the recorded map-value shape. The evidence establishes the rejected checker path. Native reachability of that path and any lost controlling invariant remain to be established before selecting a compiler correction. The stock checker keeps its refusals; no runtime condition or memory extent changes.

The restored candidate 4e225b7e99 has identical production-file contents to d7844ef446. Its opening record is 9581e11091. No named request gained, so these commits were saved and the aframe255 worktree was dropped through wt.sh. Saved directory: /workspaces/kprog-raw/worktrees-saved/kprog-aframe255-20261206T231205Z. The earlier 554 exact-byte host checks remain with aframe253's receipt; this collection does not repeat them.

The assigned landed snapshot stays Tracee 140/169 -> 140/169, arm64 total 264/349 -> 264/349, named table-length group 0/7 -> 0/7 accepted. These are carried snapshot counts, with zero added acceptances here. Other applications retain their recorded census counts.

The generation exit status is 0, pipeline.done says complete, and relay collections aframe253-1 and aframe253-2 both exited 0. Transfer server PID 540553 and pipeline PID 540554 have exited. No job remains for this collection.

Next step: trace the native type-table index, its selected length, and the 48-byte argument source for the six-request P0x1f80 group. Establish path reachability and the controlling invariant. Preserve a genuine semantic refusal; if lowering lost a proven source invariant, implement that correction in a fresh task worktree and obtain first verdicts only for changed B lacking retained acceptance. Current B already has indexed refusals and needs no additional load. This bounded step ends with the measured cause and instruction evidence recorded.
