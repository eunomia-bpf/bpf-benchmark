Scope: arm64 Tetragon post-JJoagQ; acceptance 0/1 before and 0/1 after.
Production: none committed or landed. Receipt records the measured loop-head differences.
Existing 8a2ee35673 B: refused at processing limit, 16,777,217 processed, B17576/P0x1918; direct frame 368 B, rounded chain 384 B. Verification commit a8a175f07dfddceb184ddb70209e77c37ac75ac2.
Capture collected and analyzed once: 1,362,626 captured instruction records.
Top targets: B17142/P0x18fc, 1,483 visits; B27670, 1,476 visits (neighboring source records P0x1a30, exact head unmapped); B7931/P0x1544, 1,152 visits.
Heaviest target: fp-264 has 288 distinct printed values. Its twelve first direct overlapping accesses overwrite the slot before any direct read; two intervening map lookup calls remain in the path analysis.
No generation, bsame comparison, new verdict claim/load, or new capture was performed. Existing B and verdict retained.
Completed server 1809448 stopped. No background task job remains.
Restored candidate prerequisites saved and worktree dropped: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe354-20261207T194411Z/uncommitted.patch.
Exact next step: restore that saved patch in a fresh task worktree; retain the generated MIR/frame-layout intermediate, map fp-264 to its MIR object and resolve indirect access/call effects. Then change its proven private lifetime, check focused semantics, generate only post-JJoagQ, compare retained B using bsame.py, claim/load a changed B once if rounded chain <=512 B, and land only on named-request gain.
Blocker for a production lifetime change: physical-slot to MIR/native-value mapping and indirect-access effects are not yet established. All measured distinctions are in loop-head-evidence.json and private-slot-evidence.json.
Receipt: kprog/results/verify-tasks/atetframe354/README.md.
