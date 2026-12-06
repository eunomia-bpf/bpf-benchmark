# atetframe145

Candidate 193b38c1b816689c738c4de0ea08ab69576cbca0 was generated successfully. Both objects differ from their atetframe139 generation-2 predecessors under bsame.py. Each acquired a reservation under atetframe142, was loaded once in a 16 GiB Spark1 guest, and has an indexed refused verdict. The load used kprog/verify commit c65d03ba6587a59916d4e33853e8757c12664b10. The original accepted post-TNNfTY B on master retains its acceptance.

| Named request | Earlier candidate frame | 193b38c1b8 deepest direct access | Verdict | First refusal | Processed | P instruction |
|---|---:|---:|---|---|---:|---|
| Tetragon post-BZEDvA | 640 B | 656 B | refused | B349, stack write offset -608 size 8 | 589 | P0x4c, ldur w23, [x22, #63] |
| Tracee post-TNNfTY | 380 B | 372 B | refused | B9776, map-value pointer interval | 3661 | P0x2c64, str x21, [sp, #88] |

The Tetragon ordered MIR contains 19 ordinary stack cells totaling 176 B and 60 spill cells totaling 476 B. Tracee contains 19 ordinary cells totaling 184 B and 24 spill cells totaling 188 B. Instruction evidence and source mappings are retained alongside the verdicts. Raw logs, objects and request contexts remain under /workspaces/kprog-raw/atetframe142/.

Named retained counts: Tetragon 0/1 to 0/1; Tracee 1/1 to 1/1; BCC, Cilium, Katran and OTel each 0/0 to 0/0. These are the task's named cohort, rather than an application census. New first loads: 2 refused, 0 accepted. No retained accepted object was regenerated or loaded.

## Next candidate

495df45c23 makes compact tag reads volatile at their complete 64-bit cell width. Both halves retain 64-bit volatile loads in optimized LLVM IR; logical tags, architectural payloads and invalidation rules remain intact. Three targeted tests pass, including the independent tag model over 15 capacities and the optimized read-width check. The first test invocation recorded a missing unversioned clang binary; the fixed test uses the workspace LLVM 18 path. This candidate remains unlanded while generation runs.

Generation pipeline PID 780158 started near 08:55:51Z in /var/tmp/kprog-worktrees/kprog-atetframe139; expected generation completion about 09:03-09:06Z. Generation processes alone receive the 6 GiB virtual-memory limit. The pipeline writes /workspaces/kprog-raw/atetframe145/generate.{log,rc}, runs prepare-candidate.py and candidate-frame-evidence.py, compares against 193b38c1b8 with bsame.py, and reserves only different, unindexed objects. A prepared first-load request uses relay req/atetframe145-1.sh, Spark1 and a 16 GiB guest outside that limit. Transfer server PID is written to server.pid when preparation finishes.

Exact next step: read generate.rc, prepare.rc and frame.rc. If preparation succeeded and a result archive exists, run python3 /workspaces/kprog-raw/atetframe145/collect.py, then summarize its logs with coordinator/tools/vlog.py. Preserve every same/indexed verdict. Land with wt.sh land atetframe139 only when post-BZEDvA gains and the changed post-TNNfTY B is accepted. Otherwise map refusals to P and save/drop with wt.sh drop atetframe139. The worktree TTL expires about 11:16Z; preserve committed candidates and remove it before that deadline. No external blocker; current dependency is candidate generation and its first loads.
