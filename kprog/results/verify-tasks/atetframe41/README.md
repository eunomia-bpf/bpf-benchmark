# Arm64 Tetragon frame candidate verdicts

Tetragon named cohort: 0/16 retained accepted before and after. Representatives: 0/2 before and after. Other applications were outside this task. Two newly reserved B objects were loaded once each on Spark1. No production change landed.

Candidate 1d6e1491c4456a62dfbffff57cb8e38b39b54992 generated both representatives successfully. generation.rc and candidate.rc were 0. Direct frames and rounded call chains were 448 B for both. post-BZEDvA contains 561,430 instructions; post-JJoagQ contains 550,481. Each B differs from its retained atetframe38 B according to bsame. The external frame stages remain experimental and are not integrated into frame_allocation.

| Request | Candidate verdict | First refusal instruction | Processed instructions |
| --- | --- | --- | --- |
| post-BZEDvA | refused | B537039 | 17,198 |
| post-JJoagQ | refused | B535902 | 17,102 |

post-BZEDvA reaches an invalid function call, CALL -1, without a nearby executable-section relocation. post-JJoagQ reaches map-value pointer arithmetic with an unbounded scalar minimum at ADD64 R2,R8. instruction-evidence.json retains the checker messages, state excerpts, executable instructions and nearby relocation symbols. Each verdict is durably indexed next to its B and candidate commit; previous verdicts remain recorded.

The load used verification source commit c65d03ba6587a59916d4e33853e8757c12664b10. prepare.py initially stopped because inner_shapes.py could not reconstruct the recorded shapes. It then reused each request's explicit atetframe38 shapes, checked against the retained request context and metadata: 16 outer maps per request. shape-sources.json records the source hashes. Claims returned 1 (reserved) for both, under task atetframe40. The package and returned archive identities were checked, and collect.py indexed both verdicts. No generation memory limit applied to guest loads.

The atetframe40 worktree was saved and removed at 21:08:36Z, before its TTL. Candidate commits remain in the object store and patches in /workspaces/kprog-raw/worktrees-saved/kprog-atetframe40-20261205T210836Z. The HTTP server PID 230332 was stopped after collection. Spark worker PID 1751878 completed and uploaded both verdicts. No background jobs remain. Raw evidence is /workspaces/kprog-raw/atetframe40 and /workspaces/kprog-raw/atetframe41.

Next step: Trace post-BZEDvA B537039 (invalid function call: CALL -1, with no nearby executable-section relocation) back to the emitted call and source operation; trace post-JJoagQ B535902 (ADD64 R2,R8, map-value pointer arithmetic with an unbounded scalar minimum) back to its scalar definition and interval comparison. Use the saved candidate and instruction-evidence.json; preserve genuine semantic refusals. Fix the measured lowering defect, generate only these still-refused representatives, compare retained B using bsame, and claim/load each different B once. Integrate the external frame stages into frame_allocation only after the representatives gain, compare integrated B with loaded B, then land and process the other fourteen.
