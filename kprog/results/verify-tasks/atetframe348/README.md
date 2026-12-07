atetframe348: native UXTW memory-index lowering committed; validation running.

Production candidates, committed and unlanded in /var/tmp/kprog-worktrees/kprog-atetframe348:
- 2b89199b17 Preserve native paired stack coordinates in pointer saves and restores. Restores c69067191d prerequisites onto master 28352e0e01, preserving the newer halfword comparison and gotol changes.
- 4fdf9fc498 Preserve native UXTW when reading memory index cells. Production delta: 12 header lines and two freeze evidence rows; the accompanying test initially adds 92 lines.
- 0f60101b6f Check index narrowing after the scalar-cell store. Test delta: two additions and one deletion.

The retained c69067191d B was refused at B62584 after 37,333 processed instructions. The nearest generated native caller is P0x150c, the byte load using X19 and W9 UXTW. B62579 stores W9's word result in the scalar cell at offset 160; B62583 reloads it as an unconstrained 64-bit scalar before the inlined address addition. The artifact's direct frame is 360 B, rounded chain 384 B; the checker reported 352 B. Earlier retained endpoints remain B39020/P0x4d0/15,027 at 51a41c9668 and B63522/P0x1b30/16,519,241 at 18e757ef06.

The new lowering reads the native index once and retains its existing UXTW with an identity operand barrier before the generated modifier operation. It preserves register values, immediate addition, shift order and flags. Twelve focused tests pass; the two index tests also pass after refining the emitted-code check to inspect narrowing after the cell store. Removing the identity barrier removes that narrowing in the regression input. The B for the new production candidate has no verdict yet.

Named accepted/total before -> currently recorded after, per application: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Full application counts belong to the census.

Generation PID 1767173; continuation pipeline PID 1767174. Started about 2026-12-07T16:34Z; generation estimate about 480 seconds, followed by one Spark guest load and transfer if B differs and the claim is reserved. Raw output /workspaces/kprog-raw/atetframe348/. Pipeline records generate.rc, candidate-frame.json, candidate-bsame.txt, claim.rc, load-results.json, instruction-evidence.json, vlog.txt and finish-status.json. Compare against c69067191d B in atetframe346. Same, retained and busy stop before a load; a rounded chain above 512 B stays unloaded. Transfer port 54348; current pod 10.42.1.20; relay request atetframe348-1.sh. Guest loads remain outside the generation-only 6 GB limit.

The predecessor worktree atetframe346 was saved and dropped at 2026-12-07T16:33:12Z after reading its existing load once. No new claim or load for its B was made. Saved path /workspaces/kprog-raw/worktrees-saved/kprog-atetframe346-20261207T163312Z/.

Exact next step: after PID 1767174 exits, read finish-status.json and the phase outputs once. Summarize each new load with vlog.py. On acceptance, land atetframe348 with wt.sh land and commit the final receipt. On refusal, retain the first endpoint, native mapping and processed count next to the three earlier endpoints; save/drop atetframe348 and continue from that measured instruction. On a generation, frame or transfer error, finish only the missing step without repeating a completed claim or load. Worktree TTL ends about 2026-12-07T19:30Z; land or drop before then.

Blocker: validation output is pending; no external blocker. No production change has landed.
