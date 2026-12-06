# Arm64 post-BZEDvA frame-ordering result

Recovered the completed atetframe125 generation and load from /workspaces/kprog-raw/atetframe124/. Candidate bbdd27ddde83c8ccad63739fe4c4cba6d9c5e78c orders pointer-capable frame cells before scalar cells while retaining their contents, lifetimes and alignment. Its supporting chain is 08b5b86e41, b4ac43dc1f, 063f28a066 and df699d0270. These production commits remain saved, with no landing.

The candidate B differs from the retained e2c3eb841f B under bsame.py (executable section kprobe/trusted). Its claim exited 1 (reserved); one 16 GiB Spark guest load recorded refused at B572 after 1,064 processed instructions. The eight-byte store uses R10-536. The most recent recorded R7 type before the store is scalar. The indexed B digest is 9f1438cba808fdd875cb3d9d38c8a1744a07b3bc8de7359144dfaec9f7d859cc. The load used kprog/verify commit c65d03ba6587a59916d4e33853e8757c12664b10. This recovery generated and loaded zero additional B.

The BTF source record at B564 covers B572 and exactly matches renderer line 653, native P0x74, ARM64_OP_LOAD. first-refusal-mapping.json preserves the decoded store and source mapping. The earlier e2c3eb841f B retains its refused verdict at B749/P0x164 after 1,228 processed instructions. Each verdict stays with its B.

The predecessor's focused test log records 35 tests passing. Its synthetic backend-order check records the final declared frame cell moving from -560 to -8; the actual program retains the separately measured refusal above.

Counts on landed source: Tetragon post-BZEDvA 0/1 before and 0/1 after. BCC, Cilium, Katran, OTel and Tracee each have zero named requests. The conditional fifteen requests retain their existing verdicts and were neither generated nor loaded here. Whole-application totals remain the census's responsibility.

Saved and removed the task worktree with wt.sh drop atetframe125: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe125-20261206T070023Z. All five production commits and their patches remain available there. No pending generation, transfer server or guest job remains for this step.

Exact next step: restore that saved chain through wt.sh. Identify the scalar R7 spill's live interval at B572/P0x74 in the machine frame allocation, and reuse an earlier dead cell or rematerialize the value with its native arithmetic unchanged to keep the access within 512 bytes. Regenerate only post-BZEDvA after a justified change, compare against the retained bbdd27ddde B with bsame.py, claim, and load a changed unindexed B once. Land on a named gain, then address the conditional fifteen. Blocker to landing: the recorded frame refusal. No infrastructure blocker.
