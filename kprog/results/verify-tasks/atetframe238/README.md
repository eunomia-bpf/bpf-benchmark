atetframe238: reduce private storage before another stack-write coordinate change.

Production candidates (saved unless completion names a landed change):
31ca4d0a4e Restore measured stack-write candidate for storage reduction
6561d7ce95 Reconstruct shifted private spills from stable stored operands
Design basis: kprog/docs/design.md compilation step 2 specializes the faithful ISA interpreter to P and compiles B before ordinary static checking. No post-verification transformation is added.

Predecessor 51f7849219 completed at 592 B, 256779 instructions, 19 default objects and 52 spill objects. It was saved and dropped without a claim or load. The retained e15887d196 B remains refused at 16777217 processed instructions; first refusal B231568/P0x598. Its frame is 504 B with 41 spills. These records remain with their respective B.

The new candidate reconstructs a shifted private spill from a stable stored operand with the original ordered operations. Reloads require an identical reaching expression on every incoming path; independent stored lifetimes may use different expressions. Observable roots, missing definitions and changed roots retain storage. All 66 focused tests pass. The predecessor's before/ordered MIR each yields zero reconstructed slots with this pass.

Backward direct-frame liveness reports a 536 B live set across 67 packable objects at machine block 4453 (.loopexit962060); excluded objects account for another 56 B. This is the existing packer's conservative CFG estimate, not a proof of minimum frame size. live-frame-evidence.json retains the block instructions and debug locations. The estimate motivates reducing the live interface rather than another coloring-only change.

Source: 6561d7ce955c8b10fda95ec120e2d1004d4554a4. State: generation. Completion: {}.
Candidate frame: pending B. Instructions: pending.
Generation uses this worktree's kprog/verify/gen.py under a 6 GiB process limit. Guest loads, if eligible, use 16 GiB outside that limit. B is compared with both retained e15887d196 and the latest 51f7849219 object before an indexed first load. A frame above 512 B gets no claim or load.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee 0/0 -> 0/0 each. Full application totals belong to the coordinator census.
Background PIDs: {"driver": "784423", "pipeline": "788161"}. Raw output: /workspaces/kprog-raw/atetframe238. Generation expected 2-10 minutes after launch; eligible Spark result 5-15 minutes after transfer. The driver finalizes the receipt and removes its worktree on completion.
Exact next step: Inspect complete.json, frame-evidence.json, latest-bsame.txt and load-results.json. The completion driver measures B, compares retained objects, reserves and loads only eligible changed B once, then lands a named gain or saves and drops the worktree. If it reports frame-exceeds-512, continue with a region cut or shorter saved-stack-value lifetimes at machine block 4453 (.loopexit962060), using live-frame-evidence.json; another coordinate change or a coloring-only change has no measured gain here.
Blockers: predecessor frame exceeds 512 B; candidate measurement pending.
