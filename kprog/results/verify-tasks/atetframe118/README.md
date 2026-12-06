# Arm64 Tetragon array provenance and stack spill

2026-12-06, continued in atetframe122 from atetframe118 and atetframe120.

The saved candidate chain contains cd4146d18d (context tags through scalar spills), 4ca34d82b0 (proved arithmetic operand intervals), 83e4ce9425 (physical register alias dependencies, carrying the 0641e38aac change), and e2c3eb841f (array lookup bounds across callee saves). These commits remain candidates; none landed in this step. The production change follows the design's faithful ISA interpreter specialized to the source program and ordinary stock static checking.

At 83e4ce9425, post-BZEDvA generated a different B and its single indexed load was refused at B167752 after 10,015 processed instructions. That record remains with its B. At e2c3eb841f636d21a381cd996e61186b755db2c4, generation completed with a clean source diff; bsame.py reported different against the preceding B. The atetframe120 reservation permitted one load in a 16 GiB arm64 KVM guest on spark1. Collection checked the transferred inputs and results against their recorded hashes and added the refusal to the shared verdict index. The verification source is c65d03ba6587a59916d4e33853e8757c12664b10.

The e2c3eb841f B is refused at B749 after 1,228 processed instructions. The instruction stores an eight-byte map_value pointer from R3 to R10-544. The exact BTF source statement matches the candidate renderer at line 1510, P0x164, an ARM64_OP_ALU_REG address calculation. This is the first observed refusal for this B; it supplies no checker verdict for the later P0x558 path. The durable B digest is f42dd5e321b4359331909d3397736a4c02968f10d4d50d755604faa1dbc9a4c2.

The source analysis separately establishes the filter_map type-2 lookup origin at P0x58 and x19's source-relative offset interval [0, 1023] within the 4096-byte value. On the recorded caller context, x19 has that fact at P0x554 and P0x1454; the paired store records it at stack cell -136. P0x558 has the same must fact after return. Unknown stores conservatively discard exact stack cells; the attached context records include those losses. No absolute allocator address follows from the map shape. Eleven focused provenance tests and four physical register alias tests pass. The earlier test logs remain in the raw directory.

| Application / named scope | Accepted before | Accepted after on landed source |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1 |
| BCC | 0 named | 0 named |
| Cilium | 0 named | 0 named |
| Katran | 0 named | 0 named |
| OTel | 0 named | 0 named |
| Tracee | 0 named | 0 named |

The other fifteen requests were conditional on a named gain and retain their existing verdicts; none was generated or loaded here. These are task-scope counts; application totals come from the coordinator's census.

The worktree was saved with wt.sh drop atetframe118 to /workspaces/kprog-raw/worktrees-saved/kprog-atetframe118-20261206T063908Z and removed. The completed pipeline PID 619358 and transfer-server PID 623435 have ended. No generation or load remains pending. Raw objects, logs and transfer archives remain under /workspaces/kprog-raw/atetframe118/, with the array candidate under array-gen/ and its load under array-run/. The supplied map-first.py accepts the restored source tree as its argument; source /workspaces/kprog-raw/atetframe103/target.env before rendering. It maps existing B without generation or loading.

Exact next step: restore the saved four-commit candidate chain with wt.sh in a fresh task worktree. Inspect the typed spill allocation for B749/P0x164 and keep its map_value pointer and scalar offset in their ordinary type domains while bringing the private frame within 512 bytes. Preserve native address arithmetic and the saved x19 facts. Regenerate only post-BZEDvA after a justified lowering change, compare with the retained e2c3eb841f B, claim its context, and load a changed unindexed B once. A named gain permits landing and then the conditional fifteen requests. The corresponding post-JJoagQ task has its own address layout and retains its earlier refusal; the local handoff is coordinator/cx/atetframe117/atetframe122-handoff.md.

Blocker to landing: the recorded stack-frame refusal at B749/P0x164. No infrastructure blocker remains.
