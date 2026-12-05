# Arm64 Tetragon frame continuation

Tetragon retained acceptance: 0/16 before and 0/16 after. This task performs verification work only.

## Completed predecessor

Candidate f23998611b63f7568c0ba1bcad678b7a0a782e47 generated post-BZEDvA and post-JJoagQ with matching source identities, empty source diffs and status generated. Both main frames are 856 B, rounded to 864 B, with zero pseudo-calls. bsame reports each object different from its atetframe21 predecessor. Zero loads and zero claims were made because the frames exceed 512 B. The worktree was saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe22-20261205T153134Z.

## Master baseline slot evidence

Baseline B was generated at a52566867f27e4019a8dae180518ddd2e9fce08c. Its arm64 local header and range shaping header match the atetframe23 starting tree. Slot liveness satisfies the dataflow equations at all 495740 and 498154 instructions. Each physical eight-byte slot has its access spans and liveness range count in master-slot-inventory.tsv; complete disjoint CFG liveness ranges remain under /workspaces/kprog-raw/atetframe23/master/REQUEST-slot-ranges.json.

| Request | Frame B | Direct live peak B | Largest affine-root groups |
| --- | ---: | --- | --- |
| BZEDvA | 856 | 816 at B180130 | -368: 64 B, -144: 56 B, -392: 40 B |
| JJoagQ | 856 | 820 at B136546 | -368: 64 B, -424: 56 B, -144: 56 B |

The groups name distinct destination spill slots reached by loads from the stated root offset at the direct-live peak. A destination slot can have different reaching definitions on different paths; group byte counts are not additive. master-frame-evidence.json records reaching stores, exact instruction indices, source locations, root loads, destination offsets and access spans. The first group has eight distinct eight-byte spill slots in each request, reached from root -368; representative reaching stores are B6418 and B6327.

## Packing candidate

Candidate 31572f42ac packs sixteen complete four-bit stack tags into each metadata word. The preceding layout used one word per tag for the first 25 slots. This preserves each complete tag and its update operations. Production code changes: five insertions and eleven deletions in kprog/verifier_range_shaping.h; one freeze evidence row. The local header is unchanged. Candidate generation uses its own worktree, two workers on CPUs 8-19, and a 6 GB virtual-memory limit on generation only. The candidate commit contains no receipt files.


Snapshot 2026-12-05T15:38:48.809863+00:00. Generation status: running. Shell PID 1004512 and generator PID 1004513 remain active. Expected finish: 2026-12-05T15:47Z (estimate). Log: /workspaces/kprog-raw/atetframe23/generate-candidate.log. Status: /workspaces/kprog-raw/atetframe23/candidate.rc. Objects and generation identities: /workspaces/kprog-raw/atetframe23/candidate/gen/REQUEST/. Compiler scratch: /var/tmp/kprog-tmp/atetframe23/candidate. The worktree is /var/tmp/kprog-worktrees/kprog-atetframe23, created around 2026-12-05T15:33Z; its three-hour TTL ends around 18:33Z. The session ends with measured baseline cause and candidate generation handed off under the no-wait rule.

The candidate remains committed only in its task worktree. No production changes landed. No request received a new checker verdict. The other fourteen requests retain their preceding records with zero generation or reload.
